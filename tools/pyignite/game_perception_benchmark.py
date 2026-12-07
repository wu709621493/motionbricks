"""PT-PYI-003: fictional game arithmetic and synthetic perception checks.
Independent NumPy reference benchmark; not the production PyIgnite runtime.
"""
import json
from itertools import product
import numpy as np


def run():
    # Community wiki game data, accessed 2026-12-07. Unarmored toy model.
    damage = np.array([[30, 30, 42], [30, 30, 45]], dtype=int)
    cumulative = np.cumsum(damage, axis=1)
    totals = cumulative[:, -1]
    # Only the documented three-hit sequence; no timing or fourth hit assumed.
    hp = np.arange(1, 121)
    finished = cumulative[:, :, None] >= hp[None, None, :]
    hits = np.where(finished.any(axis=1), finished.argmax(axis=1) + 1, 0)
    differing = hp[hits[0] != hits[1]].tolist()
    # Four independent binary labels: actual control, perceived ownership,
    # formal entitlement, autonomy. Exhaustive synthetic counterexamples,
    # not frequencies of real behavior or measured human cognition.
    states = np.array(list(product((0, 1), repeat=4)), dtype=int)
    control, perceived, entitlement, autonomy = states.T
    control_without_entitlement = int(np.sum((control == 1) & (entitlement == 0)))
    perceived_without_control = int(np.sum((perceived == 1) & (control == 0)))
    perception_without_autonomy = int(np.sum((perceived == 1) & (autonomy == 0)))
    assert totals.tolist() == [102, 105]
    assert hits[:, 99].tolist() == [3, 3]
    assert differing == [103, 104, 105]
    assert hits[:, 105].tolist() == [0, 0]
    assert len(states) == 16 and np.linalg.matrix_rank(np.column_stack([np.ones(len(states)), states])) == 5
    assert control_without_entitlement == perceived_without_control == perception_without_autonomy == 4
    return {
        'synthetic_only': True, 'numpy_version': np.__version__,
        'assertion_groups_passed': 6,
        'game': {'weapon_order': ['Polaris', 'Dark Star'], 'damage': damage.tolist(),
                 'cumulative': cumulative.tolist(), 'totals': totals.tolist(),
                 'relative_total_difference_pct': round(float((totals[1]/totals[0]-1)*100), 4),
                 'hits_at_100_hp': hits[:, 99].tolist(),
                 'differing_hp_in_1_to_120': differing, 'zero_means_not_reached_in_three_hits': True},
        'perception': {'synthetic_state_count': len(states), 'design_rank_with_intercept': 5,
                       'control_without_entitlement': control_without_entitlement,
                       'perceived_ownership_without_control': perceived_without_control,
                       'perceived_ownership_without_autonomy': perception_without_autonomy},
        'limitations': ['not production PyIgnite', 'no actual game timing, armor, or character stats',
                        'synthetic truth-table counts are not empirical probabilities']
    }


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
