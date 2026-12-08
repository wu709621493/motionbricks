"""Synthetic application-first decision fixtures; not empirical AI performance."""
import json
from pathlib import Path

# name, model score, task benefit, cost, risk, accessible (arbitrary units)
CASES = {
    'simple': [('traditional', 0, 9, 1, 0, True), ('small', 5, 9, 3, 1, True), ('frontier', 10, 9, 8, 1, True)],
    'small_wins': [('traditional', 0, 2, 1, 0, True), ('small', 5, 12, 3, 1, True), ('frontier', 10, 13, 8, 1, True)],
    'frontier_wins': [('traditional', 0, 2, 1, 0, True), ('small', 5, 5, 3, 1, True), ('frontier', 10, 24, 8, 1, True)],
    'unsafe_frontier': [('small', 5, 8, 3, 1, True), ('frontier', 10, 30, 8, 3, True)],
    'access_gap': [('small', 5, 8, 3, 1, True), ('frontier', 10, 30, 8, 1, False)],
    'over_budget': [('small', 5, 8, 3, 1, True), ('frontier', 10, 30, 11, 1, True)],
    'no_eligible': [('frontier', 10, 30, 8, 3, True)],
    'no_positive_value': [('small', 5, 2, 3, 1, True)],
}

def choose(rows, mode):
    eligible = [r for r in rows if r[3] <= 10 and r[4] <= 1 and r[5] and r[2] > r[3]]
    if not eligible:
        return {'choice': 'defer', 'net': 0}
    r = max(eligible, key=lambda x: (x[1] if mode == 'model' else x[2]-x[3], -x[3], x[0]))
    return {'choice': r[0], 'net': r[2]-r[3]}

def main():
    rows = {k: {'model': choose(v, 'model'), 'application': choose(v, 'application')} for k,v in CASES.items()}
    expected = ['traditional', 'small', 'frontier', 'small', 'small', 'small', 'defer', 'defer']
    checks = {k: v['application']['choice'] == e for (k,v),e in zip(rows.items(), expected)}
    assert all(checks.values())
    print(json.dumps({'synthetic': True, 'cases': rows, 'checks': checks, 'passed': sum(checks.values())}, indent=2, sort_keys=True))

if __name__ == '__main__':
    main()
