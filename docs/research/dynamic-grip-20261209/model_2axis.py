"""Exploratory yaw/roll grip model; CPU standard library, no human data."""
import csv
import math
import sys
from functools import lru_cache

PHONES = {"iPhone X": (1125, 458), "Pixel 5": (1080, 432)}
ANGLES = tuple(i / 4 for i in range(-32, 33))


def pitch(px, ppi):
    return 25.4 * px / ppi / 10


def transform(x, y, yaw, roll):
    # Rotate around screen longitudinal centreline first (roll), then normal (yaw).
    a, b = map(math.radians, (yaw, roll))
    u, z = x * math.cos(b), -x * math.sin(b)
    return u * math.cos(a) - y * math.sin(a), u * math.sin(a) + y * math.cos(a), z


@lru_cache(None)
def candidates(p, x, H):
    # Right-thumb rest point (3p,35,H); mirror x, yaw, roll for the left hand.
    y = 35.0
    rows = []
    for a in ANGLES:
        for b in ANGLES:
            u, v, w = transform(x, y, a, b)
            r = math.dist((3*p, y, H), (u, v, w))
            # First-order angular position uncertainty, combined as an RMS proxy.
            jitter = math.hypot(math.hypot(x, y)*math.radians(a), x*math.radians(b))
            rows.append((a, b, r, jitter))
    return rows


def run(p, cy, cr, q, H=8.0):
    totals = [0.0]*4
    roll_abs = roll_signed = yaw_abs = 0.0
    for x in (2.5*p, 1.5*p, 0.5*p, -0.5*p):
        def score(row):
            a, b, r, j = row
            sigma = math.hypot(1.5, q*j)
            return 80 + 85*math.log2(1+r/p) + cy*abs(a) + cr*abs(b) + 300*math.erfc(p/(2*math.sqrt(2)*sigma))
        rows = candidates(p, x, H)
        fixed = score((0, 0, math.hypot(3*p-x, H), 0))
        yaw = min(score(row) for row in rows if row[1] == 0)
        roll = min(score(row) for row in rows if row[0] == 0)
        best = min(rows, key=score)
        both = score(best)
        assert both <= min(yaw, roll) + 1e-9 and max(yaw, roll) <= fixed + 1e-9
        for i, val in enumerate((fixed, yaw, roll, both)):
            totals[i] += val/4
        yaw_abs += abs(best[0])/4
        roll_abs += abs(best[1])/4
        roll_signed += best[1]/4
    return (*totals, 100*(1-totals[3]/totals[0]), 100*(1-totals[3]/totals[1]), yaw_abs, roll_abs, roll_signed)


def self_test():
    assert transform(4, 35, 0, 0) == (4, 35, 0)
    assert transform(0, 35, 0, 8) == (0, 35, 0)
    assert transform(15, 35, 0, 5)[2] < 0 < transform(-15, 35, 0, 5)[2]
    for a, b in ((5, -8), (-5, 8), (8, 8)):
        u, v, w = transform(12, 35, a, b)
        assert abs(math.hypot(u, v, w)-math.hypot(12, 35)) < 1e-10
        U, V, W = transform(-12, 35, -a, -b)
        assert max(abs(U+u), abs(V-v), abs(W-w)) < 1e-10
    for px, ppi in PHONES.values():
        p = pitch(px, ppi)
        r = run(p, 1000, 1000, 0.1)
        assert max(abs(v-r[0]) for v in r[1:4]) < 1e-9 and r[6] == r[7] == 0
        r = run(p, 1.5, 1000, 0.1)
        assert abs(r[1]-r[3]) < 1e-9 and r[7] == 0
        r = run(p, 1000, 0.25, 0.1)
        assert abs(r[2]-r[3]) < 1e-9 and r[6] == 0
    print("two-axis self-tests passed", file=sys.stderr)


def main():
    self_test()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["phone", "yaw_ms_deg", "roll_ms_deg", "jitter_ratio", "thumb_height_mm", "fixed_ms", "yaw_only_ms", "roll_only_ms", "both_ms", "both_gain_pct", "extra_vs_yaw_pct", "mean_abs_yaw_deg", "mean_abs_roll_deg", "mean_signed_roll_deg"])
    for name, (px, ppi) in PHONES.items():
        p = pitch(px, ppi)
        # 36 main cases; four extra height-sensitivity cases, same cheap settings.
        params = [(cy, cr, q, 8) for cy in (1.5, 4, 9) for cr in (0.25, 1.5) for q in (0.1, 0.35, 0.8)]
        params += [(1.5, 0.25, 0.1, H) for H in (0, 16)]
        for cy, cr, q, H in params:
            writer.writerow([name, cy, cr, q, H, *[f"{v:.6f}" for v in run(p, cy, cr, q, H)]])


if __name__ == "__main__":
    main()
