"""GBFCA preliminary computational review. Requires Python 3, NumPy, SciPy.
Run: python gbfca_analysis.py --out results
Real evidence: published group summaries only, no individual animal data.
Power: Gaussian, balanced independent farms, fixed two-country contrast.
"""
import argparse, csv, json, math
from pathlib import Path
import numpy as np
from scipy.stats import t, norm
from scipy.special import roots_genlaguerre
from scipy.optimize import brentq

# Neubauer et al., Animals 2020, 10, 1727, Table 1.
# https://doi.org/10.3390/ani10101727 ; group means, reported percentages rounded.
NAMES=['acetate','propionate','butyrate','valerate','caproate','isobutyrate','isovalerate']
PHASES=['MC','HCwk2','HCwk3','HCwk4']
PROFILES=np.array([[75.5,14.3,4.3,1.14,.16,3.9,.84],[73.9,13.4,5.3,1.11,2.09,3.9,.36],[74.8,13.8,5.2,1.01,.46,4.3,.46],[74.4,13.1,4.8,.99,2.49,3.8,.38]])
TOTAL=np.array([55.7,88.9,83.,86.])

def bc_similarity(x,y):
    x,y=np.array(x,float),np.array(y,float)
    if x.shape!=y.shape or not np.isfinite(x).all() or not np.isfinite(y).all() or np.any(x<0) or np.any(y<0) or (x+y).sum()<=0:
        raise ValueError('Comparable nonnegative, nonempty vectors required')
    return float(1-np.abs(x-y).sum()/(x+y).sum())

def power(k,m,rho,d,alpha=.05):
    if k<2 or m<1 or not 0<=rho<1 or not 0<alpha<1: raise ValueError('Invalid design')
    v=rho+(1-rho)/m
    df=2*k-2
    critical=t.ppf(1-alpha/2,df)
    ncp=d/math.sqrt(2*v/k)
    # Integrate over chi-square denominator using generalized Gauss-Laguerre quadrature.
    nodes,weights=roots_genlaguerre(96,df/2-1)
    cutoff=critical*np.sqrt(2*nodes/df)
    return float(np.dot(weights/weights.sum(),norm.sf(cutoff-ncp)+norm.cdf(-cutoff-ncp)))

def simulated_power(k,m,rho,d,alpha=.05,rep=50000,seed=20261211):
    rng=np.random.default_rng(seed)
    # Farm-mean distribution exactly implied by Gaussian random intercept model.
    sd=math.sqrt(rho+(1-rho)/m)
    a=rng.normal(0,sd,(rep,k)); b=rng.normal(d,sd,(rep,k))
    pooled=(a.var(1,ddof=1)+b.var(1,ddof=1))/2
    statistic=(b.mean(1)-a.mean(1))/np.sqrt(2*pooled/k)
    return float(np.mean(abs(statistic)>t.ppf(1-alpha/2,2*k-2)))

def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main(out):
    out.mkdir(parents=True,exist_ok=True)
    closed=PROFILES/PROFILES.sum(1,keepdims=True)
    # Multiplication of group means gives approximate concentration vectors, not means of individual products.
    approx=closed*TOTAL[:,None]
    rows=[]
    for i in range(1,4):
        rows.append(dict(reference='MC',comparison=PHASES[i],composition_similarity=bc_similarity(closed[0],closed[i]),approx_concentration_similarity=bc_similarity(approx[0],approx[i]),total_scfa_change_pct=100*(TOTAL[i]/TOTAL[0]-1)))
    write_csv(out/'published_summary_reanalysis.csv',rows)
    write_csv(out/'published_scfa_input.csv',[dict(phase=p,total_scfa_mmol_L=float(TOTAL[i]),**dict(zip(NAMES,PROFILES[i]))) for i,p in enumerate(PHASES)])
    powers=[]
    for k,m in [(10,20),(10,18),(20,10),(15,20)]:
        for rho in [.01,.05,.10,.20]:
            for alpha in [.05,.05/190]:
                powers.append(dict(farms_per_country=k,cows_per_farm=m,icc=rho,alpha=alpha,design_effect=1+(m-1)*rho,effective_n_per_country=k*m/(1+(m-1)*rho),power_d_0_3=power(k,m,rho,.3,alpha),power_d_0_5=power(k,m,rho,.5,alpha),power_d_0_8=power(k,m,rho,.8,alpha),mde_80=brentq(lambda d:power(k,m,rho,d,alpha)-.8,0,5)))
    write_csv(out/'power_sensitivity.csv',powers)
    sim=simulated_power(10,20,.10,.5)
    exact=power(10,20,.10,.5)
    assert abs(sim-exact)<.015
    assert abs(bc_similarity([1,2],[1,2])-1)<1e-12
    assert bc_similarity([1,0],[0,1])==0
    assert abs(power(10,20,.1,0)-.05)<1e-6
    assert power(20,10,.1,.5)>exact
    assert np.allclose(closed.sum(1),1)
    summary=dict(scope='Published group summaries only; no raw individual data',source='https://doi.org/10.3390/ani10101727 Table 1',nmr_nominal_hits={'rumen':64/160,'urine':30/177,'feces':4/188},monte_carlo=dict(reps=50000,seed=20261211,analytic=exact,simulation=sim),checks='PASS')
    (out/'validation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2));print(rows)
    for p in powers:
        if p['farms_per_country']==10 and p['cows_per_farm']==20 and p['alpha']==.05:print(p)
    for p in powers:
        if p['icc']==.1 and p['alpha']==.05:print('allocation',p['farms_per_country'],p['cows_per_farm'],p['power_d_0_5'])
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=Path('results'));main(parser.parse_args().out)
