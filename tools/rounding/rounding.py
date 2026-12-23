"""Audit exact reported numbers and explicit threshold claims, one row per outcome."""
import argparse
import csv
import json
import re
from decimal import Decimal as D, ROUND_HALF_EVEN, ROUND_HALF_UP, localcontext
import numpy as np
from pathlib import Path
import sys

# Use the repository's MotionBricks package even when run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pyignite"))
from pyignite import FCBlock

MODES = {"half_up": ROUND_HALF_UP, "half_even": ROUND_HALF_EVEN}
FIELDS = "id kind shown op cutoff claim raw mode steps".split()


def number(s):
    if not isinstance(s, str) or not re.fullmatch(r"[+-]?(?:[0-9]{1,40}(?:\.[0-9]{1,40})?|\.[0-9]{1,40})", s):
        raise ValueError(f"expected fixed-point decimal, got {s!r}")
    return D(s)


def prepare(row):
    name, kind, display, op, cutoff, claim, raw, mode, steps = (row[k] for k in FIELDS)
    if not name or kind not in ('p', 'value') or op not in ('<','<=','>','>='):
        raise ValueError('invalid id, kind or comparison')
    if claim not in ('yes','no','') or mode not in MODES:
        raise ValueError('invalid claim or mode')
    d, t = number(display), number(cutoff)
    x = number(raw) if raw else None
    rule = MODES[mode]
    places = -d.as_tuple().exponent
    path = [places]
    if steps:
        if not re.fullmatch(r'[0-9]{1,2}(>[0-9]{1,2})*',steps):
            raise ValueError('invalid steps')
        path = list(map(int,steps.split('>')))
        if path[-1]!=places or path[0]>40 or any(a<=b for a,b in zip(path,path[1:])):
            raise ValueError('steps must descend to displayed precision')
    if kind=='p' and any(not 0<=v<=1 for v in (d,t,x) if v is not None):
        raise ValueError('p outside [0,1]')
    unit = D(1).scaleb(-places)
    # Reverse each rounding. At intermediate stages only grid points can occur.
    lo = hi = d
    for i in reversed(range(len(path))):
        q = D(1).scaleb(-path[i])
        a,b = lo-q/2,hi+q/2
        left,right = a.quantize(q,rule)==lo,b.quantize(q,rule)==hi
        lo,hi = a,b
        if i:
            fine = D(1).scaleb(-path[i-1])
            lo += 0 if left else fine
            hi -= 0 if right else fine
    if kind=='p':
        if lo<0: lo,left = D(0),True
        if hi>1: hi,right = D(1),True
    span = ('[' if left else '(')+f'{lo},{hi}'+(']' if right else ')')
    chain = []
    if x is not None:
        y=x
        for n in path:
            y=y.quantize(D(1).scaleb(-n),rule)
            chain.append(str(y))
    # Threshold-relative exact differences in display units. Clipping preserves
    # signs. Nonzero values are bounded away from FP32 underflow.
    def margin(v):
        z=(v-t)/unit
        if z==0: return 0
        return float(max(D('1e-6'),min(abs(z),D(100))).copy_sign(z))
    vals=[lo,hi,d,x if x is not None else d]
    features=[margin(v) for v in vals]
    info=dict(row,interval=span,chain=chain,
              direct=str(x.quantize(unit,rule)) if raw else None)
    return info,features,left,right


def audit(rows,backend='fused'):
    with localcontext() as ctx:
        ctx.prec=160
        data=[prepare(r) for r in rows]
    if not data: raise ValueError('empty input')
    if len(set(a['id'] for a,*_ in data))!=len(data): raise ValueError('duplicate id')
    # Project all four margins into both directions, selecting by operator.
    eye=np.eye(4,dtype=np.float32)
    w=np.vstack((eye,-eye))
    z=np.zeros(8,np.float32)
    projection=np.hstack((w,-w))  # LReLU(u)-LReLU(-u) = 1.01u
    fc=FCBlock([(w,z),(projection,z)],backend=backend)
    scores=fc(np.asarray([v for _,v,*_ in data],dtype=np.float32))
    results=[]
    for (r,features,left,right),out in zip(data,scores):
        greater=r['op'][0]=='>'
        strict=len(r['op'])==1
        s=out[:4] if greater else out[4:]
        if not np.array_equal(np.sign(s),np.sign(features)*(1 if greater else -1)):
            raise ArithmeticError('PyIgnite sign mismatch')
        worst,best=(0,1) if greater else (1,0)
        closed=[left,right]
        always=bool(s[worst]>0 or (s[worst]==0 and (not strict or not closed[worst])))
        possible=bool(s[best]>0 or (s[best]==0 and not strict and closed[best]))
        shown,raw=map(bool,s[2:]>0 if strict else s[2:]>=0)
        claim={'yes':True,'no':False,'':None}[r['claim']]
        known=bool(r['raw'])
        matches=D(r['chain'][-1])==D(r['shown']) if known else None
        flip=shown!=raw if known else None
        if claim is None: status='NO_CLAIM'
        elif known: status='CONTRADICTED' if claim!=raw else 'SUPPORTED'
        elif always!=possible: status='UNRESOLVED'
        else: status='CONSISTENT_IF_ROUNDED' if claim==always else 'INCOMPATIBLE_IF_ROUNDED'
        r.update(status=status,display_pass=shown,raw_pass=raw if known else None,
                 sensitive=always!=possible,path_matches=matches,flip=flip,
                 direction=('gain' if shown else 'loss') if flip else None,
                 rounding_explains_conflict=bool(matches and flip and claim==shown))
        results.append(r)
    return results


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csvfile')
    ap.add_argument('--backend',choices=['fused','scalar','numpy'],default='fused')
    args=ap.parse_args()
    with open(args.csvfile,encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=FIELDS: ap.error('expected '+','.join(FIELDS))
        rows=list(reader)
        if any(None in r or None in r.values() for r in rows): ap.error('malformed row')
    print(json.dumps(audit(rows,args.backend),ensure_ascii=False,indent=2))
