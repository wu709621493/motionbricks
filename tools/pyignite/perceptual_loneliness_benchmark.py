"""PT-PYI-PL-001: deterministic synthetic fixtures, not participant data."""
import json
import math


def residual(ach, minutes):
    if ach < 0 or minutes < 0:
        raise ValueError('ACH and time must be nonnegative')
    return math.exp(-ach * minutes / 60)


def wilson(k, n, z=1.959963984540054):
    if not 0 <= k <= n or n <= 0:
        raise ValueError('invalid binomial counts')
    p = k / n
    d = 1 + z*z/n
    center = (p + z*z/(2*n))/d
    half = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return [max(0, center-half), min(1, center+half)]


def score(matrix):
    # Rows: true class; columns: fear, happy, neutral, abstain.
    total = sum(map(sum, matrix))
    answered = total - sum(row[-1] for row in matrix)
    correct = sum(row[i] for i, row in enumerate(matrix))
    return {'coverage': answered/total, 'overall_accuracy': correct/total,
            'conditional_accuracy': correct/answered if answered else None,
            'macro_recall': sum(row[i]/sum(row) for i, row in enumerate(matrix))/len(matrix)}


def main():
    a = [[6, 1, 1, 2], [1, 6, 1, 2], [1, 1, 6, 2]]
    b = [[3, 0, 0, 7], [0, 3, 0, 7], [0, 0, 3, 7]]
    sa, sb = score(a), score(b)
    checks = {
        'initial_residual': residual(2, 0) == 1,
        'half_life': math.isclose(residual(2, 30*math.log(2)), .5),
        'ventilation_order': residual(6, 30) < residual(2, 30),
        'zero_ventilation': residual(0, 120) == 1,
        'interval_contains_observed_fraction': wilson(2, 61)[0] < 2/61 < wilson(2, 61)[1],
        'abstention_coverage': sb['coverage'] < sa['coverage'],
        'conditional_accuracy_can_mislead': sb['conditional_accuracy'] > sa['conditional_accuracy'] and sb['overall_accuracy'] < sa['overall_accuracy'],
        'balanced_fixture_macro_recall': math.isclose(sa['macro_recall'], sa['overall_accuracy']),
        'all_abstain': score([[0,0,0,1],[0,0,0,1],[0,0,0,1]])['conditional_accuracy'] is None,
    }
    assert all(checks.values()), checks
    result = {'status': 'synthetic_only', 'checks': checks,
              'literature_descriptive_2_of_61': {'fraction': 2/61, 'wilson_95_interval': wilson(2,61), 'not_population_prevalence': True},
              'ventilation_only_residual': {str(ach): {str(t): residual(ach,t) for t in (0,5,30,120)} for ach in (.5,2,6)},
              'synthetic_scoring': {'A': sa, 'B': sb}}
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
