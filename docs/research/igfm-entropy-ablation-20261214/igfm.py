#!/usr/bin/env python3
"""PT-PYI-IGFM-001 v0.1; exact synthetic one-generation benchmark, not historical fit."""
import csv, itertools, math, json, hashlib
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
FACTORS=('R','M','S','L')
GROUP=np.array([.5,.3,.2]); FLAG=np.array([.2,.7,.8])
PLACE=np.array([.35,.35,.30]); SEG=np.array([[.10,.60,.30],[.60,.10,.30]])
PROFILES=np.array(list(itertools.product(range(3),range(2),range(3)))) # ancestry,status,place
G,T,Z=PROFILES.T
Gf,Gm=G[:,None],G[None,:]; Tf,Tm=T[:,None],T[None,:]; Zf,Zm=Z[:,None],Z[None,:]
A_PAIRS=list(itertools.combinations_with_replacement(range(3),2))
A_MAP=np.array([[A_PAIRS.index(tuple(sorted((i,j)))) for j in range(3)] for i in range(3)])

def H(a):
    a=np.asarray(a,dtype=float).ravel(); a=a[a>0]
    return float(-np.sum(a*np.log2(a)))

def pair_distribution(active, barrier=.2, direction=2., separation=1.):
    p=GROUP[G]*np.where(T==1,FLAG[G],1-FLAG[G])
    loc=(1-separation)*PLACE+separation*SEG if 'R' in active else np.tile(PLACE,(2,1))
    p=p*loc[T,Z]
    w=p[:,None]*p[None,:]*np.where(Gf==Gm,1,.65)*np.where(Zf==Zm,1,.35)
    if 'M' in active: w*=np.where(Tf==Tm,1,barrier)
    if 'S' in active: w*=np.where(Tf>Tm,direction,np.where(Tf<Tm,1/direction,1))
    return w/w.sum()

def scalar_pair(active, barrier=.2, direction=2., separation=1.):
    w=np.zeros((18,18))
    for i,(g,t,z) in enumerate(PROFILES):
        for j,(h,u,v) in enumerate(PROFILES):
            p=GROUP[g]*(FLAG[g] if t else 1-FLAG[g]); q=GROUP[h]*(FLAG[h] if u else 1-FLAG[h])
            p*=((1-separation)*PLACE[z]+separation*SEG[t,z]) if 'R' in active else PLACE[z]
            q*=((1-separation)*PLACE[v]+separation*SEG[u,v]) if 'R' in active else PLACE[v]
            r=(1 if g==h else .65)*(1 if z==v else .35)
            if 'M' in active and t!=u: r*=barrier
            if 'S' in active: r*=direction**(int(t)-int(u))
            w[i,j]=p*q*r
    return w/w.sum()

def offspring(w,active,rule='father'):
    # L off: randomized status independent of parents with the same marginal prevalence
    # as the selected deterministic parent rule. L on: status inherited from that parent.
    p1=float(np.sum(w*(Tf if rule=='father' else Tm)))
    child=np.zeros((3,3,2))
    for i,(g,t,z) in enumerate(PROFILES):
        for j,(h,u,v) in enumerate(PROFILES):
            s=float(t if rule=='father' else u) if 'L' in active else p1
            child[g,h,1]+=w[i,j]*s; child[g,h,0]+=w[i,j]*(1-s)
    return child

def metrics(w,c):
    y=c.sum(axis=(1,2)); mt=c.sum(axis=(0,2)); st=c.sum(axis=(0,1)); ym=c.sum(axis=2)
    ys=c.sum(axis=1); ms=c.sum(axis=0)
    a=np.zeros(6); ast=np.zeros((6,2))
    for i,j in itertools.product(range(3),repeat=2):
        a[A_MAP[i,j]]+=ym[i,j]; ast[A_MAP[i,j]]+=c[i,j]
    hy,hm,ha,hs,hym,hj=map(H,(y,mt,a,st,ym,c))
    iy=hy+hs-H(ys); im=hm+hs-H(ms); ij=hym+hs-hj
    forward=float(w[Tf>Tm].sum()); reverse=float(w[Tf<Tm].sum())
    marginal=hy+hm+ha+hs
    return dict(cross_status=forward+reverse,cross_group=float(w[Gf!=Gm].sum()),cross_place=float(w[Zf!=Zm].sum()),direction_gap=forward-reverse,forward=forward,reverse=reverse,
        H_Y=hy,H_mt=hm,H_A=ha,H_status=hs,H_Ymt=hym,H_joint=hj,H_marginal_sum=marginal,duplicate_bits=marginal-hj,duplicate_fraction=(marginal-hj)/marginal,
        I_Y_mt=hy+hm-hym,I_status_Y=iy,I_status_mt=im,I_status_Ymt=ij,I_status_A=ha+hs-H(ast),I_status_Y_given_mt=ij-im,I_status_mt_given_Y=ij-iy,
        H_status_given_Ymt=hj-hym,H_Ymt_given_A=hym-ha,I_status_direction_given_A=ij-(ha+hs-H(ast)),status1=float(st[1]),Y_A=float(y[0]),mt_A=float(mt[0]))

def evaluate(active,**kwargs):
    w=pair_distribution(active,**kwargs); c=offspring(w,active); return metrics(w,c)

def write_csv(name,rows):
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)

def main():
    sets=[frozenset(s) for k in range(5) for s in itertools.combinations(FACTORS,k)]
    full=frozenset(FACTORS); empty=frozenset(); res={s:evaluate(s) for s in sets}
    name=lambda s: ''.join(f for f in FACTORS if f in s) or 'none'
    write_csv('factorial.csv',[dict(active=name(s),**res[s]) for s in sets])
    chosen=['cross_status','cross_group','cross_place','direction_gap','I_Y_mt','I_status_Ymt','I_status_direction_given_A','H_status_given_Ymt','H_Ymt_given_A','duplicate_bits']
    write_csv('ablation.csv',[dict(removed=f,**{k:res[full][k]-res[full-{f}][k] for k in chosen}) for f in FACTORS])
    # exact Shapley decomposition, signed effects average over all coalitions
    shap=[]
    for f in FACTORS:
        row={'factor':f}
        for k in chosen:
            row[k]=sum(math.factorial(len(s))*math.factorial(3-len(s))/math.factorial(4)*(res[s|{f}][k]-res[s][k]) for s in sets if f not in s)
        shap.append(row)
    write_csv('shapley.csv',shap)
    sens=[]
    for b,d,r in itertools.product([.05,.2,.5,.8,1.],[.25,.5,1.,2.,4.],[0.,.5,1.]):
        m=evaluate(full,barrier=b,direction=d,separation=r)
        sens.append(dict(barrier=b,direction=d,separation=r,**{k:m[k] for k in chosen}))
    write_csv('sensitivity.csv',sens)
    w=pair_distribution(full); c=offspring(w,full); cm=offspring(w,full,rule='mother')
    write_csv('status_counterfactual.csv',[dict(rule=r,**metrics(w,offspring(w,a,rule=p))) for r,a,p in [('independent_father_marginal',full-{'L'},'father'),('paternal',full,'father'),('independent_mother_marginal',full-{'L'},'mother'),('maternal',full,'mother')]])
    checks={}
    def test(label,ok):
        checks[label]=bool(ok)
    test('all_pair_and_child_normalized',all(abs(pair_distribution(s).sum()-1)<1e-12 and abs(offspring(pair_distribution(s),s).sum()-1)<1e-12 for s in sets))
    scalar_error=max(float(np.max(np.abs(pair_distribution(s)-scalar_pair(s)))) for s in sets)
    test('independent_scalar_pair_reference',scalar_error<1e-14)
    test('all_no_S_pairs_symmetric',all(np.allclose(pair_distribution(s),pair_distribution(s).T,atol=1e-14,rtol=0) for s in sets if 'S' not in s))
    test('S_direction_reverse_transposes_pair_matrix',np.allclose(pair_distribution(full,direction=.5),w.T,atol=1e-14,rtol=0))
    test('no_L_status_independent',all(abs(res[s]['I_status_Ymt'])<1e-12 for s in sets if 'L' not in s))
    test('L_preserves_status_marginal',all(abs(res[s]['status1']-res[s|{'L'}]['status1'])<1e-12 for s in sets if 'L' not in s))
    test('L_does_not_change_mating',all(all(abs(res[s][k]-res[s|{'L'}][k])<1e-12 for k in ['cross_status','cross_group','cross_place','direction_gap','H_Ymt']) for s in sets if 'L' not in s))
    test('all_information_nonnegative',all(all(m[k]>=-1e-12 for k in m if k.startswith(('I_','H_','duplicate_'))) for m in res.values()))
    test('chain_rule',all(abs(m['H_joint']-m['H_Ymt']-m['H_status_given_Ymt'])<1e-12 and abs(m['duplicate_bits']-m['I_Y_mt']-m['I_status_Ymt']-m['H_A'])<1e-12 for m in res.values()))
    test('data_processing_for_unordered_ancestry',all(m['I_status_A']<=m['I_status_Ymt']+1e-12 for m in res.values()))
    test('shapley_efficiency',all(abs(sum(x[k] for x in shap)-(res[full][k]-res[empty][k]))<1e-12 for k in chosen))
    test('maternal_paternal_same_genetic_distribution',np.allclose(c.sum(axis=2),cm.sum(axis=2),atol=1e-14,rtol=0))
    test('positive_direction_gap_when_k_gt_1',all((x['direction_gap']>0 if x['direction']>1 else x['direction_gap']<0 if x['direction']<1 else abs(x['direction_gap'])<1e-12) for x in sens))
    # Independent Monte Carlo cross-check of joint child distribution, for all 16 cases.
    rng=np.random.default_rng(20261214); n=300_000; mc=[]
    for s in sets:
        ww=pair_distribution(s); cc=offspring(ww,s); idx=rng.choice(324,n,p=ww.ravel()); i,j=idx//18,idx%18
        z=T[i] if 'L' in s else (rng.random(n)<float(np.sum(ww*Tf))).astype(int)
        observed=np.bincount(G[i]*6+G[j]*2+z,minlength=18).reshape(3,3,2)/n
        err=float(np.max(np.abs(observed-cc))); mc.append(dict(active=name(s),draws=n,max_abs_joint_error=err))
    write_csv('monte_carlo.csv',mc)
    test('monte_carlo_absolute_joint_error_lt_0.005',max(m['max_abs_joint_error'] for m in mc)<.005)
    report=dict(passed=sum(checks.values()),total=len(checks),checks=checks,scalar_max_error=scalar_error,mc_max_error=max(x['max_abs_joint_error'] for x in mc),mc_draws=n*len(sets),numpy=np.__version__)
    (ROOT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2)); print('BASE',json.dumps(res[empty])); print('FULL',json.dumps(res[full])); print('ABLATION', (ROOT/'ablation.csv').read_text()); print('SHAPLEY', (ROOT/'shapley.csv').read_text())
    assert all(checks.values()),checks

if __name__=='__main__': main()
