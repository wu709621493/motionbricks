"""Reproduce PT-LL-01-B on synthetic profiles with MotionBricks PyIgnite."""

import argparse
import csv
from math import erf, sqrt
from pathlib import Path

import numpy as np
from pyignite import FCBlock
from scipy.optimize import brentq, minimize_scalar

SEED = 20261218
PER_CLASS = 5000
HEIGHTS = np.arange(1, 21) / 21
HERE = Path(__file__).resolve().parent


def lower_cusp(q, u):
    """Radius / top radius, for q = top radius / height in the study range."""
    def x(t):
        return t - np.sin(t)

    end = brentq(lambda t: x(t) / (1 - np.cos(t)) - q, 1e-4, np.pi)
    t = 2 * np.arcsin(np.sqrt(u) * np.sin(end / 2))
    return x(t) / x(end)


def fit_exponent(a):
    """Fit once on the noise-free template at the 20 interior heights."""
    result = minimize_scalar(
        lambda p: np.mean((HEIGHTS**p - a) ** 2),
        bounds=(1, 3),
        method="bounded",
    )
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def profiles():
    u = np.linspace(0, 1, 101)
    q = 0.25
    p = fit_exponent(lower_cusp(q, HEIGHTS))
    radii = np.column_stack(
        (lower_cusp(q, u), 1 - lower_cusp(q, 1 - u), u**1.5, u, u**p)
    )
    np.testing.assert_allclose(radii[[0, -1]], [[0] * 5, [1] * 5], atol=1e-12)
    yield ["z_H", "lower_cusp", "upper_cusp", "power1.5", "cone", "fit"]
    yield from np.column_stack((u, radii))


def compare(a, b, sigma, rng):
    # A positive signed projection selects the lower cusp. Opposite hidden
    # units cancel LeakyReLU because f(x) - f(-x) = 1.01 x.
    distance = np.linalg.norm(a - b)
    direction = (a - b) / distance
    layers = [
        (np.array([direction, -direction], "f"), np.zeros(2, "f")),
        (np.array([[1, -1]], "f") / 1.01, np.zeros(1, "f")),
    ]
    clean = np.repeat([a, b], PER_CLASS, axis=0)
    centered = clean + rng.normal(0, sigma, clean.shape) - (a + b) / 2
    reference = centered @ direction
    inputs = centered.astype("f")
    scores = FCBlock(layers, backend="fused")(inputs).ravel()
    scalar = FCBlock(layers, backend="scalar")(inputs).ravel()
    np.testing.assert_array_equal(scores, scalar)
    error = np.max(np.abs(scores - reference))
    if not error < 2e-6:
        raise ArithmeticError(f"FP32 projection error {error}")

    hits_a = np.count_nonzero(scores[:PER_CLASS] > 0)
    hits_b = np.count_nonzero(scores[PER_CLASS:] <= 0)
    accuracy = (hits_a + hits_b) / (2 * PER_CLASS)
    accuracy64 = np.mean((reference > 0) == (np.arange(len(reference)) < PER_CLASS))
    # Conditional on either class, signed distance is N(+/-distance/2, sigma^2).
    theory = 0.5 * (1 + erf(distance / (2 * sigma * sqrt(2))))
    return accuracy, accuracy64, error, hits_a, hits_b, PER_CLASS, theory


def tests():
    rng = np.random.default_rng(SEED)
    yield (
        "q alpha_fit competitor sigma_R max_gap_R accuracy accuracy64 "
        "score_error lower_correct other_correct n_per_class theory"
    ).split()
    for q in (0.1, 0.25, 0.5, 1.0):
        a = lower_cusp(q, HEIGHTS)
        p = fit_exponent(a)
        for name, b in (
            ("power", HEIGHTS**1.5),
            ("fit", HEIGHTS**p),
            ("upper", 1 - lower_cusp(q, 1 - HEIGHTS)),
        ):
            for sigma in (0.005, 0.01, 0.02, 0.05):
                yield [q, p, name, sigma, np.max(np.abs(a - b)), *compare(a, b, sigma, rng)]


def check(path, rows):
    with path.open(encoding="utf-8", newline="") as f:
        saved = csv.reader(f)
        header = next(rows)
        if next(saved) != header:
            raise ValueError(f"{path.name} header differs")
        for i, (old, new) in enumerate(zip(saved, rows, strict=True), 2):
            for key, value, actual in zip(header, old, new, strict=True):
                if isinstance(actual, str):
                    if value != actual:
                        raise ValueError(f"{path.name}:{i} {key} differs")
                else:
                    tol = 2e-6 if key == "score_error" else 1e-10
                    np.testing.assert_allclose(
                        float(value), actual, atol=tol, rtol=0, err_msg=f"{path.name}:{i} {key}"
                    )
    print(f"Verified {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write tables here instead of checking them")
    output = parser.parse_args().output
    for name, rows in (("profiles.csv", profiles()), ("tests.csv", tests())):
        if output is None:
            check(HERE / name, rows)
        else:
            output.mkdir(parents=True, exist_ok=True)
            with (output / name).open("w", encoding="utf-8", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main()
