"""PT-PYI-001: exploratory CPU kernel migration benchmark (not public API timing)."""
import argparse
import ctypes as C
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shlex
import statistics
import subprocess
import tempfile
import time

# Pin before importing numerical libraries; subprocess/BLAS settings are local.
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'BLIS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'
import numpy as np
import torch
import torch.nn.functional as F

SEED, ATOL, RTOL = 20261207, 2e-5, 2e-5
N = 15
PTR = C.POINTER(C.c_float)
SIZE = C.c_size_t

class Layer(C.Structure):
    _fields_ = [('size_in', SIZE), ('size_out', SIZE), ('weight', PTR), ('bias', PTR)]

def ptr(a):
    assert a.dtype == np.float32 and a.flags.c_contiguous and np.isfinite(a).all()
    return a.ctypes.data_as(PTR)

def outptr(a):
    return a.ctypes.data_as(PTR)  # output and scratch are uninitialized

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def metrics(actual, ref):
    delta = np.abs(actual.astype(np.float64) - ref.astype(np.float64))
    bad = delta > ATOL + RTOL * np.abs(ref.astype(np.float64))
    return dict(max_abs=float(delta.max()), rmse=float(np.sqrt(np.mean(delta**2))),
                elements=int(delta.size), outside=int(bad.sum()), passed=bool(np.isfinite(actual).all() and not bad.any()))

def timed(fn):
    for _ in range(3): fn()
    samples = []
    for _ in range(N):
        start = time.perf_counter_ns(); fn(); samples.append((time.perf_counter_ns()-start)/1000)
    return dict(median_us=statistics.median(samples), samples_us=samples)

def check(status):
    if status: raise RuntimeError(f'kernel returned {status}')

def run(lib):
    lib.ignite_pe.argtypes = [SIZE, SIZE, PTR]
    lib.ignite_linear.argtypes = [SIZE]*3 + [PTR]*4 + [C.c_int]
    lib.ignite_fc.argtypes = [C.POINTER(Layer), SIZE, SIZE, PTR, PTR, PTR, SIZE]
    lib.ignite_pe.restype = lib.ignite_linear.restype = lib.ignite_fc.restype = C.c_int
    rng = np.random.default_rng(SEED)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.set_default_dtype(torch.float32)
    result = {'fc': [], 'pe': []}
    for rows, ni, width, no in [(1,32,64,16), (64,128,256,64)]:
        x = rng.standard_normal((rows,ni), dtype=np.float32)
        layers = [(rng.standard_normal((o,i),dtype=np.float32)/np.float32(math.sqrt(i)),
                   rng.standard_normal(o,dtype=np.float32)*np.float32(.1))
                  for i,o in [(ni,width),(width,width),(width,no)]]
        layers = [(np.ascontiguousarray(w), np.ascontiguousarray(b)) for w,b in layers]
        desc = (Layer*len(layers))(*(Layer(w.shape[1],w.shape[0],ptr(w),ptr(b)) for w,b in layers))
        tx = torch.from_numpy(x)
        tl = [(torch.from_numpy(w),torch.from_numpy(b)) for w,b in layers]
        def torch_ref():
            h = tx
            for i,(w,b) in enumerate(tl):
                h = F.linear(h,w,b)
                if i+1<len(tl): h = F.leaky_relu(h,.01)
            return h.numpy()
        def numpy_ref(dtype=np.float32):
            h = x.astype(dtype,copy=False)
            for i,(w,b) in enumerate(layers):
                h = h @ w.astype(dtype,copy=False).T + b.astype(dtype,copy=False)
                if i+1<len(layers): h = np.where(h<0,h*dtype(.01),h)
            return h
        def scalar():
            h = x
            for i,(w,b) in enumerate(layers):
                y = np.empty((rows,w.shape[0]),np.float32)
                check(lib.ignite_linear(rows,w.shape[1],w.shape[0],ptr(h),ptr(w),ptr(b),outptr(y),int(i+1<len(layers))))
                h = y
            return h
        def fused(chunk):
            y = np.empty((rows,no),np.float32)
            for a in range(0,rows,chunk):
                b = min(a+chunk,rows)
                workspace = np.empty((2,b-a,width),np.float32)
                check(lib.ignite_fc(desc,len(layers),b-a,ptr(x[a:b]),outptr(y[a:b]),outptr(workspace),width))
            return y
        ref, oracle = torch_ref(), numpy_ref(np.float64)
        base = timed(torch_ref)
        for name, fn, scratch in [('torch',torch_ref,None),('numpy',numpy_ref,None),('native_scalar',scalar,None),('native_fused',lambda:fused(rows),2*rows*width*4),('native_fused_chunk8',lambda:fused(8),2*min(8,rows)*width*4)]:
            y = fn(); timing = base if name=='torch' else timed(fn)
            result['fc'].append(dict(rows=rows, dims=[ni,width,width,no],backend=name,
                parity=metrics(y,ref), fp64_reference=metrics(y,oracle), timing=timing,
                speed_ratio=base['median_us']/timing['median_us'], fused_scratch_bytes=scratch))
    for n,d in [(17,32),(256,512),(4096,64)]:
        def torch_pe():
            pe = torch.zeros(n,d)
            pos = torch.arange(n).unsqueeze(1).float()
            div = torch.exp(torch.arange(0,d,2,dtype=torch.float)*-(math.log(10000.0)/d))
            pe[:,0::2] = torch.sin(pos*div); pe[:,1::2] = torch.cos(pos*div)
            return pe.unsqueeze(1).numpy()
        def native_pe():
            out = np.empty((n,1,d),np.float32)
            check(lib.ignite_pe(n,d,outptr(out))); return out
        ref = torch_pe(); y = native_pe(); a,b = timed(torch_pe),timed(native_pe)
        result['pe'].append(dict(n=n,d=d,parity=metrics(y,ref), torch_timing=a,native_timing=b,
                                speed_ratio=a['median_us']/b['median_us']))
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kernel-dir',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--output',type=Path,required=True)
    args = p.parse_args(); root=args.kernel_dir.resolve()
    compiler=shlex.split(os.environ.get('CXX','c++'))
    flags=['-std=c++17','-O2','-fPIC','-fno-fast-math','-ffp-contract=off','-Wall','-Wextra',
           '-dynamiclib' if platform.system()=='Darwin' else '-shared']
    with tempfile.TemporaryDirectory() as tmp:
        so=Path(tmp)/('libpyignite.dylib' if platform.system()=='Darwin' else 'libpyignite.so')
        subprocess.run(compiler+flags+[str(root/'kernels.cpp'),'-o',str(so)],check=True)
        report=dict(schema=1, seed=SEED, atol=ATOL, rtol=RTOL, repeats=N, warmups=3,
            platform=platform.platform(), machine=platform.machine(), python=platform.python_version(),
            numpy=np.__version__, torch=torch.__version__, torch_threads=1,
            compiler=subprocess.check_output(compiler+['--version'],text=True).splitlines()[0], flags=flags,
            source_sha256={k:sha(root/k) for k in ('kernels.cpp','kernels.h')},
            scope='synthetic finite FP32, direct private C ABI, no production API or hardware parity certification',
            **run(C.CDLL(str(so))))
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print('FC failures:',sum(not r['parity']['passed'] for r in report['fc']), 'PE failures:',sum(not r['parity']['passed'] for r in report['pe']))

if __name__=='__main__': main()
