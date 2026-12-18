"""Recompute public margins and exhaustive synthetic counterexamples. No people."""
import argparse
import csv
import itertools
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
EM = HERE.parent / 'PT-PYI-EM-001'
sys.path.insert(0, str(EM))
from reproduce import stage_sources


def engine(work, source):
    stage_sources(work, source)
    folder = work / 'engine'
    subprocess.run([sys.executable, '-B', 'build.py'], cwd=folder, check=True)
    sys.path[:0] = [str(folder), str(EM / 'engine')]
    import pyignite
    if Path(pyignite.__file__).resolve() != folder / 'pyignite/__init__.py':
        raise ImportError('unexpected backend')
    return pyignite


def scenarios(lib):
    # Five binary switches: notice, spare time, cross-check, revise, stop.
    rows = list(itertools.product([0, 1], repeat=5))
    design = []
    labels = []
    for easy, prompt in itertools.product([0, 1], repeat=2):
        for notice, time, check, revise, stop in rows:
            act = notice * max(time, easy)
            verify = max(check, prompt)
            design.append([act, verify, revise, stop])
            labels.append((easy, prompt))
    x = np.asarray(design, dtype=np.float32)
    # Conjunctions k=1..4 via positive part(sum(inputs) - (k-1)).
    # Paired leaky-ReLU channels cancel the negative slope.
    w = np.tril(np.ones((4, 4), dtype=np.float32))
    b = -np.arange(4, dtype=np.float32)
    eye = np.eye(4, dtype=np.float32)
    layers = [(np.vstack([w, -w]), np.r_[b, -b]),
              (np.hstack([eye, .01 * eye]) / (1 - .01**2), np.zeros(4, 'f'))]
    reference = np.cumprod(x.astype(float), axis=1)
    for mode in ('scalar', 'numpy', 'fused'):
        block = lib.FCBlock(layers, backend=mode)
        y = block(x)
        np.testing.assert_allclose(y, reference, rtol=0, atol=1e-6)
        np.testing.assert_array_equal(y, block(x))
    yield ['easy', 'prompt', 'patterns', 'act', 'also_check', 'also_revise', 'also_stop']
    for key in sorted(set(labels)):
        subset = np.rint(y)[[k == key for k in labels]]
        yield [*key, len(subset), *subset.sum(axis=0).astype(int).tolist()]


def jobs():
    p = 39500 / 170280800
    yield ['draws', 'at_least_one', 'model']
    for n in (1, 30, 100, 500, 1000, 2987, 2988, 3000, 5000, 10000, 20000):
        yield [n, f'{-math.expm1(n * math.log1p(-p)):.9f}', 'iid_jobs_2025_US']


def bounds():
    yield ['T_assumed', 'A_assumed', 'joint_low', 'joint_high', 'A_given_T_low', 'A_given_T_high']
    for t in (2, 5, 10, 20, 50, 95, 100):
        lo, hi = max(0, t + 10 - 100), min(t, 10)
        yield [t, 10, lo, hi, round(lo / t, 6), round(hi / t, 6)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--engine-dir', type=Path)
    parser.add_argument('--write', action='store_true')
    opts = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        lib = engine(work, opts.engine_dir)
        for name, rows in [('jobs', jobs()), ('bounds', bounds()), ('design', scenarios(lib))]:
            path = work / (name + '.csv')
            with path.open('w', newline='', encoding='utf-8') as f:
                csv.writer(f, lineterminator='\n').writerows(rows)
            if opts.write:
                (HERE / path.name).write_bytes(path.read_bytes())
            elif path.read_bytes() != (HERE / path.name).read_bytes():
                raise ValueError('mismatch: ' + name)
        print('PyIgnite', lib.__version__, '3 backends x 512 values, 3 CSVs OK')


if __name__ == '__main__':
    main()
