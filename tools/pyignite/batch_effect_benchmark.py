"""PT-PYI-002: synthetic design/variance/cost checks; no laboratory data."""
import json
import numpy as np


def run():
    # Intercept, operator indicator, batch indicator. Confounded vs crossed.
    confounded = np.array([[1, o, o] for o in (0, 1) for _ in range(4)], float)
    crossed = np.array([[1, o, b] for o in (0, 1) for b in (0, 1) for _ in range(2)], float)
    beta = np.array([100., 0., 12.])  # no operator effect; batch offset only
    y = confounded @ beta
    naive_gap = float(y[4:].mean() - y[:4].mean())
    estimated = np.linalg.lstsq(crossed, crossed @ beta, rcond=None)[0]
    # Illustrative independent additive standard deviations (arbitrary units).
    manual_sd = float(np.sqrt(3**2 + 8**2 + 2**2))
    auto_sd = float(np.sqrt(3**2 + 2**2 + 2**2))
    # Systematic machine offset persists despite lower variance.
    auto_bias = 10.
    manual_rmse = manual_sd
    auto_rmse = float(np.sqrt(auto_sd**2 + auto_bias**2))
    # Independent retries, constant per-attempt all-in costs, assumed probabilities.
    manual_cost, manual_p, auto_p = 1000., .6, .9
    break_even = manual_cost * auto_p / manual_p
    assert np.linalg.matrix_rank(confounded) == 2
    assert np.linalg.matrix_rank(crossed) == 3
    assert np.allclose(estimated, beta)
    assert auto_sd < manual_sd < auto_rmse
    assert np.isclose(break_even, 1500.)
    return {
        'synthetic_only': True,
        'design': {'confounded_rank': 2, 'crossed_rank': 3,
                   'naive_operator_gap': naive_gap,
                   'crossed_coefficients': estimated.round(8).tolist()},
        'variance': {'manual_sd': round(manual_sd, 6), 'auto_sd': round(auto_sd, 6),
                     'manual_rmse': round(manual_rmse, 6), 'biased_auto_rmse': round(auto_rmse, 6)},
        'cost': {'manual_expected_cost': round(manual_cost/manual_p, 2),
                 'auto_expected_cost_equal_attempt_cost': round(manual_cost/auto_p, 2),
                 'auto_break_even_attempt_cost': round(break_even, 2)},
        'assertion_groups_passed': 5,
    }


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
