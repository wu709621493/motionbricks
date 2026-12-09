"""Independent ideal calorimetry fixture; not production PyIgnite or hardware data."""
import json
import math

CP = 4.186  # kJ/(kg*K), approximated as 4.186 kJ/(L*K) for water


def model(power_kw, hours, recovery, liters, tokens):
    values = (power_kw, hours, recovery, liters, tokens)
    if not all(math.isfinite(v) for v in values):
        raise ValueError('finite inputs required')
    if power_kw < 0 or hours < 0 or not 0 <= recovery <= 1 or liters <= 0 or tokens < 0:
        raise ValueError('invalid input domain')
    energy_kwh = power_kw * hours
    heat_kwh = energy_kwh * recovery
    degree_liters = heat_kwh * 3600 / CP
    return {
        'electric_kwh': energy_kwh,
        'recovered_heat_kwh': heat_kwh,
        'ideal_temperature_rise_C': degree_liters / liters,
        'HLB_token_per_L_C': tokens / degree_liters if degree_liters else None,
        'token_per_kWh': tokens / energy_kwh if energy_kwh else None,
        'L_C_per_million_tokens': degree_liters * 1e6 / tokens if tokens else None,
    }


def benchmark():
    m = model(10, 2.5, 0.8, 1000, 1_000_000)
    assert math.isclose(m['ideal_temperature_rise_C'], 17.20019111323459)
    assert m['recovered_heat_kwh'] == 20
    assert m['electric_kwh'] == 25
    assert math.isclose(m['HLB_token_per_L_C'] * m['L_C_per_million_tokens'], 1e6)
    assert math.isclose(model(10, 2.5, .8, 2000, 1e6)['HLB_token_per_L_C'], m['HLB_token_per_L_C'])
    assert model(10, 2.5, 0, 1000, 1e6)['HLB_token_per_L_C'] is None
    assert model(10, 2.5, .8, 1000, 0)['L_C_per_million_tokens'] is None
    assert model(0, 2.5, .8, 1000, 1e6)['token_per_kWh'] is None
    for invalid in [(10, 2.5, 1.1, 1000, 1e6), (10, 2.5, .8, 0, 1e6), (10, -1, .8, 1000, 1e6), (math.nan, 2.5, .8, 1000, 1e6)]:
        try:
            model(*invalid)
        except ValueError:
            continue
        raise AssertionError('invalid input accepted')
    return {'status': '12 checks passed', 'evidence': 'synthetic ideal model only', 'example_assumptions': {'power_kw': 10, 'hours': 2.5, 'recovery': .8, 'liters': 1000, 'tokens_hypothetical': 1000000}, 'example': m}


if __name__ == '__main__':
    print(json.dumps(benchmark(), indent=2, sort_keys=True, allow_nan=False))
