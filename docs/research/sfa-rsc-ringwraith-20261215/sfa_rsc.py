"""PT-PYI-SFA-RSC-001: synthetic design stress test, NOT empirical data.
Python 3 + numpy/scipy/scikit-learn. No minors' sexual data; no real persons.
Run: OPENBLAS_NUM_THREADS=1 python sfa_rsc.py
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import csv
from pathlib import Path
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

ROOT=Path(__file__).resolve().parent
SEEDS=range(20261215,20261223)
N=16000
WORLDS={'early_sensitive':(.8,.3,0.),'equal_unit_weights':(.55,.55,0.),'no_specific_romance':(0.,.55,0.),'latent_selection_only':(0.,.55,.9)}

def b(rng,x): return rng.binomial(1,expit(x))
def z(rng,n): return rng.standard_normal(n)
def rsc(seed,world):
    rng=np.random.default_rng(seed); n=N
    e,l,h,u=(z(rng,n) for _ in range(4))
    # e: family support, l: baseline social ease, h: unobserved common cause,
    # u: preference for dating. All are synthetic standardized scores.
    opportunity=.45*e+.25*l+z(rng,n)
    peer=.45*e+.35*l+z(rng,n)
    autonomy=.5*opportunity+.25*e+z(rng,n)
    early,late,hidden=WORLDS[world]
    d=b(rng,-.2+.45*opportunity+.4*l+.65*u+hidden*h)
    quality=d*(.35*e+.35*l+.25*autonomy+z(rng,n)+hidden*.6*h)
    adult=.25*peer+.2*l+z(rng,n)
    money=.25*e+z(rng,n)
    # No direct causal term for dating occurrence: only quality, where specified.
    skill=b(rng,-.1+.35*e+.3*l+.45*peer+.35*autonomy+early*quality+late*adult+hidden*h)
    intention=b(rng,-.35+.5*u+.25*l+z(rng,n)*.3)
    # Separate adult-only outcome, conditional on wanting family formation.
    realized=b(rng,-.7+.75*skill+.8*money+.25*e)
    x={'baseline':np.c_[e,l,u], 'opportunity_autonomy':np.c_[opportunity,autonomy],
       'peer':peer[:,None], 'dating_presence':d[:,None], 'dating_quality':quality[:,None],
       'adult_learning':adult[:,None], 'adult_resources':money[:,None]}
    assert np.all(quality[d==0]==0)
    return x,skill,intention,realized

def sfa(seed,coupled):
    rng=np.random.default_rng(seed+991); n=N
    # All observations here are synthetic adults with an initial experience.
    education,autonomy,meaning=(z(rng,n) for _ in range(3))
    m=b(rng,-.2+.55*meaning+.2*education)
    barrier=b(rng,-.2+.45*education+.35*autonomy+.35*m)
    # Deliberately hypothetical additive vs interaction-generating worlds.
    eta=-.2+.25*education+.5*autonomy+.4*meaning+.2*m+.1*barrier+coupled*1.0*m*barrier
    y=b(rng,eta)
    x={'education':education[:,None], 'autonomy_meaning':np.c_[autonomy,meaning],
       'medium':m[:,None],'barrier':barrier[:,None],'interaction':(m*barrier)[:,None]}
    assert len(set(zip(m,barrier)))==4
    return x,y

def evaluate(x,y,seed,drop=(),mask=None):
    mat=np.concatenate([v for k,v in x.items() if k not in drop],axis=1)
    rng=np.random.default_rng(seed+19)
    idx=np.arange(len(y)) if mask is None else np.flatnonzero(mask)
    idx=rng.permutation(idx); cut=int(.7*len(idx)); tr,te=idx[:cut],idx[cut:]
    model=LogisticRegression(C=1000,max_iter=300,solver='lbfgs').fit(mat[tr],y[tr])
    p=model.predict_proba(mat[te])[:,1]
    return log_loss(y[te],p,labels=[0,1])/np.log(2)

def main():
    rows=[]
    for seed in SEEDS:
        for world in WORLDS:
            x,skill,intention,realized=rsc(seed,world)
            for target,y,mask,groups in [
                ('adult_skill',skill,None,{'dating_presence':('dating_presence',),'dating_quality':('dating_quality',),
                 'dating_joint':('dating_presence','dating_quality'),'peer':('peer',), 'adult_learning':('adult_learning',),
                 'opportunity_autonomy':('opportunity_autonomy',),'adult_resources':('adult_resources',)}),
                ('adult_goal_realization_given_intent',realized,intention==1,{'adult_resources':('adult_resources',),'adult_skill':('adult_skill',)})]:
                xx=x if target=='adult_skill' else {**x,'adult_skill':skill[:,None]}
                full=evaluate(xx,y,seed,mask=mask)
                for group,drop in groups.items():
                    reduced=evaluate(xx,y,seed,drop,mask)
                    rows.append((world,target,seed,group,full,reduced,reduced-full))
        for coupled in (0,1):
            x,y=sfa(seed,coupled); full=evaluate(x,y,seed)
            for group,drop in {'interaction':('interaction',),'autonomy_meaning':('autonomy_meaning',),'education':('education',),
                'medium_barrier_joint':('medium','barrier','interaction')}.items():
                reduced=evaluate(x,y,seed,drop)
                rows.append(('sfa_coupled' if coupled else 'sfa_additive','adult_expression_update',seed,group,full,reduced,reduced-full))
    assert len(rows)==8*(4*9+2*4)
    assert np.isfinite(np.array([r[-3:] for r in rows])).all()
    # Full/reduced identical splits within each seed/world/outcome. No claim of exact MI.
    with (ROOT/'ablation_runs.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['world','target','seed','removed','full_bits','reduced_bits','delta_bits']); w.writerows(rows)
    keys=sorted(set((r[0],r[1],r[3]) for r in rows)); summary=[]
    for key in keys:
        a=np.array([r[-1] for r in rows if (r[0],r[1],r[3])==key]);
        summary.append((*key,len(a),a.mean(),a.std(ddof=1),a.min(),a.max()))
    with (ROOT/'ablation_summary.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['world','target','removed','replicates','mean_delta_bits','sd_delta_bits','min','max']);w.writerows(summary)
    lookup={r[:3]:r[4] for r in summary}
    checks={
      'expected_rows':len(rows)==352,
      'eight_replicates':all(r[3]==8 for r in summary),
      'quality_early_larger_than_adult':lookup['early_sensitive','adult_skill','dating_quality']>lookup['early_sensitive','adult_skill','adult_learning'],
      'no_specific_romance_near_zero':abs(lookup['no_specific_romance','adult_skill','dating_joint'])<.002,
      'latent_selection_predictive':lookup['latent_selection_only','adult_skill','dating_joint']>.001,
      'resource_goal_predictive':all(lookup[w,'adult_goal_realization_given_intent','adult_resources']>.01 for w in WORLDS),
      'sfa_coupling_detected':lookup['sfa_coupled','adult_expression_update','interaction']>.001,
      'sfa_additive_interaction_near_zero':abs(lookup['sfa_additive','adult_expression_update','interaction'])<.002,
    }
    print('Checks:',checks, 'PASS',sum(checks.values()),'/',len(checks))
    for w,t,g,k,mu,sd,lo,hi in summary:
        print(f'{w:24s} {t:36s} {g:23s} {mu:+.6f} +/- {sd:.6f}')
    assert all(checks.values())

if __name__=='__main__': main()
