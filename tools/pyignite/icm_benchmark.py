"""PT-PYI-ICM-001: deterministic synthetic identification fixture, not human data."""
from itertools import product
import json
import numpy as np


def evaluate():
    x = np.array(list(product((0, 1), repeat=5)), dtype=np.int64)
    a, z = x[:, 0], x[:, 1:]
    p = 2 * a + z.sum(axis=1)
    naive = (p >= 4).astype(np.int64)
    adjusted = (p - z.sum(axis=1)) // 2
    overlaps = {str(k): [int(((p == k) & (a == j)).sum()) for j in (0, 1)]
                for k in range(7)}
    best_p_only_errors = sum(min(v) for v in overlaps.values())
    pairs = {}
    for i, name in enumerate(('training', 'resources', 'match', 'opportunity')):
        base = x[x[:, i + 1] == 0]
        changed = base.copy()
        changed[:, i + 1] = 1
        score = lambda w: 2 * w[:, 0] + w[:, 1:].sum(axis=1)
        pairs[name] = {'pairs': int(len(base)), 'all_score_deltas_one': bool(np.all(score(changed) - score(base) == 1))}
    checks = {
        'all_32_states': len(x) == 32,
        'balanced_ability': int(a.sum()) == 16,
        'same_score_different_ability': all(min(overlaps[str(k)]) > 0 for k in (2, 3, 4)),
        'naive_errors_six': int((naive != a).sum()) == 6,
        'optimal_score_only_errors_six': best_p_only_errors == 6,
        'known_model_recovers_ability': bool(np.array_equal(a, adjusted)),
        'four_single_factor_checks': all(v['all_score_deltas_one'] and v['pairs'] == 16 for v in pairs.values()),
        'no_context_effect_control': bool(np.array_equal((2*a >= 2).astype(np.int64), a)),
    }
    if not all(checks.values()):
        raise AssertionError(checks)
    return {'study_id': 'PT-PYI-ICM-001', 'data_type': 'synthetic_fixture_only',
            'formula': 'P=2*A+T+R+M+O', 'states': len(x),
            'naive_errors': int((naive != a).sum()), 'naive_error_fraction': float((naive != a).mean()),
            'best_score_only_errors': best_p_only_errors, 'adjusted_errors': int((adjusted != a).sum()),
            'score_counts_A0_A1': overlaps, 'counterfactual_pairs': pairs,
            'checks': checks, 'passed': sum(checks.values()), 'total': len(checks),
            'all_layers_validated': False}


if __name__ == '__main__':
    print(json.dumps(evaluate(), sort_keys=True, indent=2, allow_nan=False))
