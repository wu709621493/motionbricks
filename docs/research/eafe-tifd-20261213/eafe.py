#!/usr/bin/env python3
"""EAFE synthetic benchmark. No biological sequences, no human-subject data.
Run: python eafe.py (requires numpy; outputs CSV next to script).
"""
from pathlib import Path
import csv, math
import numpy as np

N=14
REPS=2000
BUDGET=512
CHECKPOINTS=(64,128,256,512)
SEED=20261213
MIGRATION_P=.10
MASK=(1<<N)-1
POPCOUNT=np.array([i.bit_count() for i in range(1<<N)],dtype=np.int8)
K=np.arange(N+1)
TRAP=np.where(K<=2,1.,np.where(K<=6,1.-.12*(K-2),.52+.12*(K-6)))
SMOOTH=K/N
# Same score range as TRAP; relative levels in different environments never compared.
ALT=.52+.96*K/N
STRATEGIES=('greedy','neutral','valley_anneal','novelty','EAFE')
SCENARIOS=('aligned','partial_3','orthogonal_7','opposed','identical','smooth_home')
OUT=Path(__file__).resolve().parent

def wilson(x,n):
    p=x/n; z=1.95996398454; d=1+z*z/n
    center=(p+z*z/(2*n))/d
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return max(0,center-half),min(1,center+half)

def setup(seed=SEED):
    rng=np.random.default_rng(seed)
    target=rng.integers(0,MASK+1,size=REPS,dtype=np.int32)
    # Independent random axes for partial/misaligned environments.
    perm=np.argsort(rng.random((REPS,N)),axis=1)
    bits=1<<perm
    masks={d:np.bitwise_or.reduce(bits[:,:d],axis=1) if d else np.zeros(REPS,dtype=np.int32) for d in (0,3,7,14)}
    flips=1<<rng.integers(0,N,size=(BUDGET-1,REPS),dtype=np.int32)
    u=rng.random((BUDGET-1,REPS))
    return target,masks,flips,u

def run(scenario,strategy,inputs,p=MIGRATION_P):
    target,masks,flips,u=inputs
    ids=np.arange(REPS)
    state=target^MASK
    home=SMOOTH if scenario=='smooth_home' else TRAP
    alt_target=target^masks[{'aligned':0,'partial_3':3,'orthogonal_7':7,'opposed':14,'identical':0,'smooth_home':0}[scenario]]
    identical=scenario=='identical'
    # Smooth home control also has a smooth, aligned alternate environment.
    def score(x,e):
        a=home[N-POPCOUNT[x^target]]
        b=a if identical else ALT[N-POPCOUNT[x^alt_target]]
        return np.where(e,b,a)
    env=np.zeros(REPS,dtype=bool)
    current=score(state,env)
    best=current.copy()
    seen_any=np.zeros((REPS,1<<N),dtype=bool)  # visited/evaluated, not just accepted
    seen_any[ids,state]=True
    unique=np.ones(REPS,dtype=np.int32)
    hit_any=state==target
    hit_home=hit_any.copy()
    escaped=(home[N-POPCOUNT[state^target]]>home[0]+1e-10)
    first_home=np.where(hit_home,1,0)
    switches=np.zeros(REPS,dtype=np.int32)
    out={}
    for i in range(BUDGET-1):
        # All strategies get one scoring operation at each step. A migration step
        # spends that operation re-evaluating the same genotype in the new environment.
        switch=(u[i]<p) if strategy=='EAFE' else np.zeros(REPS,dtype=bool)
        proposed_env=env^switch
        candidate=np.where(switch,state,state^flips[i])
        value=score(candidate,proposed_env)
        new=~seen_any[ids,candidate]
        delta=value-current
        if strategy in ('greedy','EAFE'):
            accept=(delta>1e-10)|switch
        elif strategy=='neutral':
            accept=delta>=-1e-10
        elif strategy=='valley_anneal':
            temp=.25*(.015/.25)**(i/(BUDGET-2))
            accept=(delta>=0)|(u[i]<np.exp(np.minimum(delta,0)/temp))
        elif strategy=='novelty':
            # Pure novelty with a fixed 10% revisit probability; no target guidance.
            accept=new|(u[i]<.10)
        else: raise ValueError(strategy)
        state=np.where(accept,candidate,state)
        current=np.where(accept,value,current)
        env=proposed_env
        switches+=switch
        # Only home evaluations can update the returned home objective. An offline
        # genotype identity audit measures exploration, but is not fed to algorithms.
        best=np.where(~env,np.maximum(best,value),best)
        newly_hit=(candidate==target)&~env&~hit_home
        first_home=np.where(newly_hit,i+2,first_home)
        hit_home|=(candidate==target)&~env
        hit_any|=candidate==target
        escaped|=(~env)&(value>home[0]+1e-10)
        unique+=new
        seen_any[ids,candidate]=True
        ev=i+2
        if ev in CHECKPOINTS:
            out[ev]={'hit_home':hit_home.copy(),'hit_any':hit_any.copy(),'escape':escaped.copy(),'best':best.copy(),'unique':unique.copy(),'switches':switches.copy(),'first_home':first_home.copy()}
    return out

def summarize(scenario,strategy,p,budget,data):
    h=int(data['hit_home'].sum()); lo,hi=wilson(h,REPS)
    hits=data['first_home'][data['hit_home']]
    return dict(scenario=scenario,strategy=strategy,migration_p=p if strategy=='EAFE' else 0,budget=budget,reps=REPS,home_hits=h,home_hit_rate=h/REPS,home_ci_low=lo,home_ci_high=hi,any_hit_rate=data['hit_any'].mean(),escape_rate=data['escape'].mean(),failure_rate=1-h/REPS,mean_best_home=data['best'].mean(),mean_unique_genotypes=data['unique'].mean(),mean_switches=data['switches'].mean(),median_first_home_eval=float(np.median(hits)) if len(hits) else '')

def write(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    inputs=setup(); rows=[]; pair=[]; controls=[]; sensitivity=[]; checks=[]
    assert np.argmax(TRAP)==N and TRAP[0]==TRAP[2] and TRAP[3]<TRAP[0]
    checks.append('trap: plateau, valley, unique global maximum')
    assert np.all(np.diff(SMOOTH)>0)
    checks.append('smooth control: monotone')
    assert np.all(POPCOUNT[inputs[1][3]]==3) and np.all(POPCOUNT[inputs[1][7]]==7)
    checks.append('alternate landscape Hamming distances')
    for scenario in SCENARIOS:
        results={}
        for strategy in STRATEGIES:
            r=run(scenario,strategy,inputs); results[strategy]=r[BUDGET]
            previous=np.zeros(REPS,dtype=bool)
            for b,d in r.items():
                assert np.all(d['hit_home']<=d['hit_any']) and np.all(previous<=d['hit_home'])
                assert np.all(d['unique']<=b) and np.all(d['switches']<=b-1)
                assert np.all(d['first_home'][d['hit_home']]<=b)
                previous=d['hit_home']
                rows.append(summarize(scenario,strategy,MIGRATION_P,b,d))
        e=results['EAFE']['hit_home'].astype(float)
        for baseline in STRATEGIES[:-1]:
            diff=e-results[baseline]['hit_home'].astype(float)
            mean=diff.mean(); se=diff.std(ddof=1)/math.sqrt(REPS)
            pair.append(dict(scenario=scenario,baseline=baseline,budget=BUDGET,reps=REPS,difference=mean,ci_low=max(-1,mean-1.95996398454*se),ci_high=min(1,mean+1.95996398454*se),EAFE_only=int((diff==1).sum()),baseline_only=int((diff==-1).sum())))
        if scenario!='smooth_home':
            assert not results['greedy']['hit_home'].any() and not results['neutral']['hit_home'].any()
        else:
            assert results['greedy']['hit_home'].mean()>.99
    checks.append('all 120 strategy/scenario/checkpoint records: hit logic, monotonicity, evaluation bounds')
    checks.append('greedy/neutral trapped in all rugged controls; greedy solves smooth control')
    for scenario in ('aligned','partial_3','orthogonal_7','identical','smooth_home'):
        for p in (0.,.02,.05,.10,.20,.40):
            d=run(scenario,'EAFE',inputs,p)[BUDGET]
            sensitivity.append(summarize(scenario,'EAFE',p,BUDGET,d))
            if p==0:
                g=run(scenario,'greedy',inputs)[BUDGET]
                assert all(np.array_equal(d[k],g[k]) for k in d)
    checks.append('zero-migration EAFE exactly equals greedy in five scenarios')
    assert all(x['home_hits']==0 for x in rows if x['strategy']=='EAFE' and x['scenario']=='identical')
    checks.append('identical landscapes cannot rescue greedy EAFE')
    write('results.csv',rows);write('paired_differences.csv',pair);write('migration_sensitivity.csv',sensitivity)
    print('\n'.join('PASS '+x for x in checks))
    for scenario in SCENARIOS:
        print('\n',scenario)
        for row in rows:
            if row['scenario']==scenario and row['budget']==BUDGET:
                print(row['strategy'], 'home %.1f%% any %.1f%% escape %.1f%% unique %.1f switches %.1f'%(100*row['home_hit_rate'],100*row['any_hit_rate'],100*row['escape_rate'],row['mean_unique_genotypes'],row['mean_switches']))
    print('\nSensitivity aligned:',[(r['migration_p'],r['home_hit_rate']) for r in sensitivity if r['scenario']=='aligned'])
    print('Sensitivity partial:',[(r['migration_p'],r['home_hit_rate']) for r in sensitivity if r['scenario']=='partial_3'])

if __name__=='__main__':main()
