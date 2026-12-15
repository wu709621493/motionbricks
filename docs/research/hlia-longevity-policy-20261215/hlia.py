"""PT-PYI-HLIA-001: independent deterministic research fixture, not production PyIgnite."""
import json
import math
from collections import Counter
from itertools import product


def entropy(counts):
    n = sum(counts)
    return -sum((c / n) * math.log2(c / n) for c in counts if c)


def conditional_entropy(rows, target, features=()):
    groups = {}
    for row in rows:
        k = tuple(row[i] for i in features)
        groups.setdefault(k, Counter())[row[target]] += 1
    return sum(sum(g.values()) / len(rows) * entropy(g.values()) for g in groups.values())


def delay_loss(d, e):
    # T exponential, E[T]=e; expected lifetime share of non-retroactive benefit lost.
    return -math.expm1(-d / e)


def run():
    # Actual public aggregates; see companion text for dates and sources.
    floor, annual_spend, annual_food = 163, 20259, 6434
    ratio = 12 * floor / annual_spend
    food_ratio = 12 * floor / annual_food
    # Hypothetical eligibility, economic capability, duplicate eligibility.
    rcd = [(e, a, e) for e, a, n in [(0,0,40),(0,1,10),(1,0,20),(1,1,30)] for _ in range(n)]
    # Hypothetical credentials, independently assessed knowledge, duplicate credentials.
    ewrg = [(f, k, f) for f, k in product((0,1), repeat=2) for _ in range(25)]
    er = [conditional_entropy(rcd, 1, f) for f in [(), (0,), (0,2), (0,2,1)]]
    ek = [conditional_entropy(ewrg, 1, f) for f in [(), (0,), (0,2), (0,2,1)]]
    delay = [{'mean_remaining_years':e, 'delay_years':d, 'lost_share':delay_loss(d,e), 'alive_at_delivery':math.exp(-d/e)} for e,d in product((5,10,20,25),(0,1,3,5))]
    fiscal = [{'recipients':n, 'increase_yuan_month':b, 'annual_gross_yuan':12*n*b} for n,b in product((1_000_000,10_000_000,100_000_000),(20,50,100,200))]
    # Stylized linear trend with a pure time lag; units are years of the trend indicator.
    lag = [{'slope_per_year':s,'lag_years':d,'indicator_gap':s*d} for s,d in product((.15,.25,.35),(0,1,3,5))]
    checks = [
        ('coverage arithmetic', math.isclose(ratio, 1956/20259)),
        ('food arithmetic', math.isclose(food_ratio,1956/6434)),
        ('eligibility not sufficient', any(e==1 and a==0 for e,a,_ in rcd)),
        ('eligibility not necessary in toy world', any(e==0 and a==1 for e,a,_ in rcd)),
        ('duplicate eligibility adds no information', math.isclose(er[1],er[2])),
        ('capability residual positive', er[1]>0),
        ('target observation resolves entropy tautologically', er[3]==0 and ek[3]==0),
        ('credentials independent in toy world', math.isclose(ek[0],ek[1])),
        ('duplicate credentials add no information', math.isclose(ek[1],ek[2])),
        ('zero delay zero loss', all(r['lost_share']==0 for r in delay if r['delay_years']==0)),
        ('delay increases lost share', all(delay_loss(5,e)>delay_loss(1,e) for e in (5,10,20,25))),
        ('shorter horizon larger share', delay_loss(5,5)>delay_loss(5,25)),
        ('delay complement', all(math.isclose(r['lost_share']+r['alive_at_delivery'],1) for r in delay)),
        ('fiscal unit check', 12*100_000_000*20==24_000_000_000),
        ('zero lag zero indicator gap', all(r['indicator_gap']==0 for r in lag if r['lag_years']==0)),
    ]
    assert all(ok for _,ok in checks), checks
    return {'public_aggregate_ratios':{'consumption':ratio,'food_tobacco_alcohol':food_ratio},'toy_conditional_entropy_bits':{'columns':['unconditional','proxy','proxy_and_duplicate','proxy_duplicate_and_target'],'RCD':er,'EWRG':ek},'delay_scenarios':delay,'fiscal_scenarios':fiscal,'lag_scenarios':lag,'checks':dict(checks)}


if __name__ == '__main__':
    print(json.dumps(run(),ensure_ascii=False,indent=2,sort_keys=True))
