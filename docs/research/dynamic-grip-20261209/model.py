"""PyIgnite-style exploratory CPU model; not a measurement of typing speed."""
import math
import csv
import sys

PHONES = {"iPhone X": (1125, 458), "Pixel 5": (1080, 432)}


def pitch(px, ppi):
    return 25.4 * px / ppi / 10


def shift(theta, lever=35.0):
    return lever * math.sin(math.radians(theta))


def cost(d, p, theta, c, q, lever=35.0, sigma0=1.5):
    # One-dimensional reach projection, not a joint-angle or rigid-body fit.
    residual = abs(d - shift(theta, lever))
    sigma = math.hypot(sigma0, lever * math.radians(q * theta))
    error = math.erfc(p / (2 * math.sqrt(2) * sigma))
    return 80 + 85 * math.log2(1 + residual / p) + c * theta + 300 * error


def run(p, c, q, max_deg=8):
    distances = [p * v for v in (0.5, 1.5, 2.5, 3.5)]
    angles = [i / 4 for i in range(int(max_deg * 4) + 1)]
    best = [min(angles, key=lambda t: cost(d, p, t, c, q)) for d in distances]
    fixed = sum(cost(d, p, 0, c, q) for d in distances) / 4
    dynamic = sum(cost(d, p, t, c, q) for d, t in zip(distances, best)) / 4
    reach = sum(abs(d - shift(t)) for d, t in zip(distances, best)) / sum(distances)
    return fixed, dynamic, 100 * (1 - dynamic / fixed), sum(best) / 4, 100 * (1 - reach)


def self_test():
    assert shift(0) == 0
    assert abs(shift(5) - 3.05045) < 1e-4
    assert abs(pitch(1125, 458) - 6.2390829694) < 1e-8
    for px, ppi in PHONES.values():
        p = pitch(px, ppi)
        for c in (1.5, 4, 9, 100):
            for q in (0.1, 0.35, 0.8):
                f, m, gain, t, reach = run(p, c, q)
                assert m <= f + 1e-10 and gain >= -1e-10
                assert 0 <= t <= 8 and 0 <= reach <= 100
                assert abs(run(p, c, q, 0)[2]) < 1e-10
                if c == 100:
                    assert t == 0 and gain == 0
    print("self-tests passed", file=sys.stderr)


def main():
    self_test()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["phone", "pitch_mm", "rotation_cost_ms_per_deg", "jitter_ratio",
                     "fixed_cost_ms", "dynamic_cost_ms", "cost_reduction_pct",
                     "mean_angle_deg", "reach_reduction_pct"])
    for name, (px, ppi) in PHONES.items():
        p = pitch(px, ppi)
        for c in (1.5, 4, 9):
            for q in (0.1, 0.35, 0.8):
                writer.writerow([name, f"{p:.6f}", c, q,
                                 *[f"{v:.6f}" for v in run(p, c, q)]])


if __name__ == "__main__":
    main()
