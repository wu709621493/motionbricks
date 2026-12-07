"""PT-PYI-004: synthetic UI affordances and collaboration credit.
No human observations, game-engine tests, or operational flight model.
"""
import json
from itertools import product
import numpy as np


def run():
    # Decorative cue and programmed action eligibility: independent toy flags.
    a = np.array(list(product((0, 1), repeat=2)), dtype=int)
    visible, enabled = a.T
    errors = visible != enabled
    # A fictional cooperative puzzle: both helpers must provide a token.
    # Visibility affects display only, not puzzle completion by construction.
    s = np.array(list(product((0, 1), repeat=4)), dtype=int)
    token_a, token_b, show_a, show_b = s.T
    success = token_a & token_b
    # Counterfactual removal of A changes success iff both tokens are present.
    contribution_a = success - (0 * token_a & token_b)
    hidden_essential_a = (show_a == 0) & (contribution_a == 1)
    visible_noncontributor_a = (show_a == 1) & (contribution_a == 0)
    assert len(a) == 4 and int(errors.sum()) == 2
    assert int(((visible == 1) & (enabled == 0)).sum()) == 1
    assert int(((visible == 0) & (enabled == 1)).sum()) == 1
    assert len(s) == 16 and int(success.sum()) == 4
    assert np.array_equal(success.reshape(4, 4), np.repeat(success.reshape(4, 4)[:, :1], 4, axis=1))
    assert int(hidden_essential_a.sum()) == 2
    assert int(visible_noncontributor_a.sum()) == 6
    return {
        'synthetic_only': True,
        'assertion_groups_passed': 7,
        'affordance': {'states': len(a), 'cue_rule_mismatch_states': int(errors.sum()),
                       'false_positive_states': 1, 'false_negative_states': 1},
        'cooperative_puzzle': {'states': len(s), 'success_states': int(success.sum()),
                               'hidden_essential_a_states': int(hidden_essential_a.sum()),
                               'visible_noncontributor_a_states': int(visible_noncontributor_a.sum()),
                               'display_toggle_invariant': True},
        'limitations': ['truth-table counts not empirical probabilities',
                        'fictional puzzle rules stipulated, not inferred',
                        'no human, game-engine or production PyIgnite validation']
    }


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
