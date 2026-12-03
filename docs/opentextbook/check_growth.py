"""Recheck the published v1 targets and the proposed balanced pairing design."""
import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

TARGETS = (48, 96, 144, 192, 240)


def check():
    with Path(__file__).with_name("growth-v1.csv").open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    expected = {f"{family}{form}{version}" for family, form, version in
                product("AGESJ", "ABC", range(1, 6))}
    if len(rows) != len(expected) or {row["card"] for row in rows} != expected:
        raise ValueError("Missing or duplicated v1 cards")
    by_form = defaultdict(list)
    for row in rows:
        by_form[row["card"][:2]].append((int(row["near"]), int(row["far"])))
    hits = constant_hits = 0
    for pairs in by_form.values():
        near, far = zip(*pairs)
        if sorted(near) != list(TARGETS) or sorted(far) != list(TARGETS):
            raise ValueError("Unbalanced v1 marginal counts")
        hits += sum((x + 96 if x + 96 <= 240 else x - 144) == y for x, y in pairs)
        constant_hits += sum(y / 2 <= 120 <= 2 * y for y in far)
    if (hits, constant_hits) != (75, 60):
        raise ValueError("Recorded v1 baselines differ")
    design = list(product(TARGETS, repeat=2))
    counts = Counter(design)
    if any(counts[x, y] != 1 for x in TARGETS for y in TARGETS):
        raise ValueError("Missing candidate pair")
    # Best exact prediction using only the near value, with all 25 cells equally frequent.
    best = sum(max(counts[x, y] for y in TARGETS) for x in TARGETS)
    broad = sum(y / 2 <= 120 <= 2 * y for x, y in design)
    print(f"v1: near-only shortcut {hits}/75; constant 120 within tolerance {constant_hits}/75")
    print(f"candidate grid per family/form: best near-only exact {best}/25; constant 120 within tolerance {broad}/25")


if __name__ == "__main__":
    check()
