"""Local integrity and smoke checks for the pinned MotionBricks PyIgnite subset.

Run python3 -B engine/build.py first on Linux or macOS.
"""
import hashlib
import json
from pathlib import Path
import numpy as np

base = Path(__file__).resolve().parent


def verify():
    manifest = json.loads((base / 'provenance.json').read_text(encoding='utf-8'))
    for record in manifest['source_files']:
        content = (base / record['path']).read_bytes()
        blob = b'blob ' + str(len(content)).encode('ascii') + b'\x00' + content
        if (hashlib.sha256(content).hexdigest() != record['sha256']
                or hashlib.sha1(blob).hexdigest() != record['git_blob_sha1']):
            raise ValueError('source checksum mismatch in ' + record['path'])
    import pyignite
    if Path(pyignite.__file__).resolve() != base / 'pyignite' / '__init__.py':
        raise ImportError('engine must be loaded from the local source subset')
    W1 = np.array([[1, -1], [-1, 1]], dtype=np.float32)
    W2 = np.array([[1, 0.01], [0.01, 1]], dtype=np.float32) / np.float32(1 - .01**2)
    b = np.zeros(2, np.float32)
    X = np.array([[1, 2], [0, 0], [4, 1], [1.125, 1.5]], dtype=np.float32)
    # The outputs should equal the positive and negative parts of x0 - x1.
    delta = X[:, 0].astype(np.float64) - X[:, 1]
    ref = np.stack([np.maximum(delta, 0), np.maximum(-delta, 0)], axis=1)
    errors = {}
    for mode in ('fused', 'scalar', 'numpy'):
        op = pyignite.FCBlock([(W1, b), (W2, b)], backend=mode)
        out = op(X)
        np.testing.assert_allclose(out, ref, rtol=1e-6, atol=1e-6)
        np.testing.assert_array_equal(out, op(X))
        errors[mode] = float(np.max(np.abs(out - ref)))
    return {'version': pyignite.__version__, 'source_checksums_verified': len(manifest['source_files']),
            'repeat_equal': True, 'max_abs_difference_to_float64': errors}


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
