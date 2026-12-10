"""Synthetic policy-invariance checks; not human data or a validated scale."""
import json
from itertools import product


def evaluate(case):
    """Toy decision rule for a candidate communication protocol."""
    understanding = sum(case['understanding']) / len(case['understanding'])
    boundary_ok = all(case['boundaries'])
    voluntary = case['voluntary']
    return {
        'understanding': understanding,
        'boundary_ok': boundary_ok,
        'eligible_for_positive_review': understanding == 1 and boundary_ok and voluntary,
    }


def main():
    checks = {'stance_invariance': 0, 'withdrawal_blocks': 0,
              'boundary_violation_blocks': 0, 'incomplete_understanding_blocks': 0,
              'valid_disagreement_passes': 0}
    cases = 0
    # Labels are arbitrary; this is not an inference of anybody's political stance.
    for u, b, voluntary in product(product((0, 1), repeat=3), product((False, True), repeat=4), (False, True)):
        base = {'understanding': u, 'boundaries': b, 'voluntary': voluntary}
        reference = evaluate(base)
        for before, after in product(('A', 'B', 'undisclosed'), repeat=2):
            case = dict(base, stance_before=before, stance_after=after)
            got = evaluate(case)
            assert got == reference
            checks['stance_invariance'] += 1
            cases += 1
            if not voluntary:
                assert not got['eligible_for_positive_review']
                checks['withdrawal_blocks'] += 1
            if not all(b):
                assert not got['eligible_for_positive_review']
                checks['boundary_violation_blocks'] += 1
            if not all(u):
                assert not got['eligible_for_positive_review']
                checks['incomplete_understanding_blocks'] += 1
            if all(u) and all(b) and voluntary and before != after:
                assert got['eligible_for_positive_review']
            if all(u) and all(b) and voluntary and before == after == 'A':
                # Two interlocutors may retain differing views; no conversion required.
                assert evaluate(dict(case, counterpart_stance='B'))['eligible_for_positive_review']
                checks['valid_disagreement_passes'] += 1
    print(json.dumps({'kind': 'synthetic_logic_only', 'cases': cases, 'checks': checks,
                      'human_data': False, 'validated_measurement': False}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
