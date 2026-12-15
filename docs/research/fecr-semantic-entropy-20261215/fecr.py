"""FECR rank/structure identification toy model; stdlib only, exact enumeration."""
import csv, itertools, math
from pathlib import Path

OUT = Path(__file__).resolve().parent
RANK_RULES = {
    'all': lambda n: True,
    'scalar': lambda n: n == 0,
    'vector': lambda n: n == 1,
    'matrix': lambda n: n == 2,
    'rank3': lambda n: n == 3,
    'non_scalar': lambda n: n >= 1,
    'rank_le2': lambda n: n <= 2,
    'rank_ge2': lambda n: n >= 2,
}
# Require rectangular structure and homogeneous element type independently.
H = list(itertools.product(RANK_RULES, (False, True), (False, True)))
TRUE = ('all', True, True)

def accepts(h, case):
    r, rect, uniform = case
    rule, need_rect, need_uniform = h
    return RANK_RULES[rule](r) and (rect or not need_rect) and (uniform or not need_uniform)

EVIDENCE = {
    'rank2_positive': ((2, True, True), True),
    'rank3_positive': ((3, True, True), True),
    'scalar_positive': ((0, True, True), True),
    'ragged_negative': ((2, False, True), False),
    'mixed_negative': ((2, True, False), False),
}
# Name alone is stipulated to have equal likelihood under every hypothesis.
# The functional-brand clue is equivalent to knowing the term accepts a rank-3
# object, *only* under the model's assumed naming-to-function link.
CONDITIONS = {
    'A_no_brand_word_only': [],
    'B_familiar_name_only': [],
    'C_functional_brand_clue': ['rank3_positive'],
    'D_no_brand_rank2_example': ['rank2_positive'],
    'E_name_only_rank2_example': ['rank2_positive'],
    'F_functional_brand_rank2_example': ['rank3_positive','rank2_positive'],
    'G_no_brand_rank3_example': ['rank3_positive'],
    'H_functional_brand_same_rank3_example': ['rank3_positive'], # no double count
    'I_scalar_and_rank3': ['scalar_positive','rank3_positive'],
    'J_plus_ragged_negative': ['scalar_positive','rank3_positive','ragged_negative'],
    'K_plus_both_negative': ['scalar_positive','rank3_positive','ragged_negative','mixed_negative'],
}
# Held-out rank/structure combinations; not actual TensorFlow constructor tests.
# A ragged case's rank is its nominal nesting depth. Mixed means no coercion.
TEST = [(1,True,True),(4,True,True),(5,True,True),
        (4,False,True),(1,True,False),(4,True,False),(3,False,False)]

def posterior(ev, eps):
    weights = []
    for h in H:
        p = 1/len(H)
        for e in dict.fromkeys(ev):
            case, label = EVIDENCE[e]
            p *= (1-eps) if accepts(h, case)==label else eps
        weights.append(p)
    z = sum(weights)
    assert z > 0
    return [w/z for w in weights]

def stats(ev, eps):
    p = posterior(ev, eps)
    entropy = -sum(w*math.log2(w) for w in p if w)
    matches = [sum(accepts(h,t)==accepts(TRUE,t) for t in TEST) for h in H]
    return dict(positive_weight_hypotheses=sum(w>0 for w in p),
                entropy_bits=entropy, entropy_reduction_bits=math.log2(len(H))-entropy,
                true_rule_posterior=p[H.index(TRUE)],
                heldout_mean_accuracy=sum(w*m/len(TEST) for w,m in zip(p,matches)),
                heldout_all_correct=sum(w for w,m in zip(p,matches) if m==len(TEST)))

def main():
    rows=[]
    for eps in (0,.05,.10,.20):
        for c,ev in CONDITIONS.items():
            rows.append(dict(condition=c,noise=eps,evidence=';'.join(ev),**stats(ev,eps)))
    with (OUT/'results.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    checks = [
        len(H)==32,
        all(accepts(TRUE,c)==y for c,y in EVIDENCE.values()),
        not set(TEST).intersection(c for c,y in EVIDENCE.values()),
        all(abs(sum(posterior(ev,eps))-1)<1e-12 for ev in CONDITIONS.values() for eps in (0,.05,.10,.20)),
        all(stats([],eps)==stats(CONDITIONS['B_familiar_name_only'],eps) for eps in (0,.05,.10,.20)),
        stats(CONDITIONS['D_no_brand_rank2_example'],0)==stats(CONDITIONS['E_name_only_rank2_example'],0),
        all(stats(CONDITIONS['C_functional_brand_clue'],eps)==stats(CONDITIONS['H_functional_brand_same_rank3_example'],eps) for eps in (0,.05,.10,.20)),
        abs(stats([],0)['entropy_bits']-5)<1e-12,
        stats(CONDITIONS['K_plus_both_negative'],0)['true_rule_posterior']==1,
        stats(CONDITIONS['K_plus_both_negative'],0)['heldout_all_correct']==1,
    ]
    assert all(checks)
    print(f'{sum(checks)}/{len(checks)} checks passed; {len(rows)} evaluations')
    for r in rows:
        if r['noise'] in (0,.10) and (r['noise']==0 or r['condition'].startswith(('I_','K_'))):
            print(r['condition'],r['noise'], *(f'{r[k]:.4f}' for k in ('entropy_bits','true_rule_posterior','heldout_mean_accuracy','heldout_all_correct')))

if __name__=='__main__':
    main()
