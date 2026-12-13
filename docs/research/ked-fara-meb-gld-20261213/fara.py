"""FARA: deterministic, synthetic population-genetic sensitivity analysis.
Not fitted to humans; fixed F is an imposed zygote autozygosity parameter,
not a pedigree or a model of repeated cousin marriage. Two independent loci,
fixed migrant allele frequencies, viability selection, no drift or demography.
"""
import csv, math
from pathlib import Path

def geno(p,F):
    return p*p+F*p*(1-p), 2*p*(1-p)*(1-F), (1-p)**2+F*p*(1-p)

def select(p,F,w):
    g=geno(p,F)
    z=[a*b for a,b in zip(g,w)]
    W=sum(z)
    return (z[0]+z[1]/2)/W, W

def run(F,m,p_ext,shift=True,s=.2,q0=.05,load=.5,old=10,new=30,new_h=1.):
    p,q=.8,q0
    rows=[]
    for t in range(old+new):
        phase='new' if shift and t>=old else 'old'
        pz=(1-m)*p+m*p_ext
        qz=(1-m)*q+m*q0
        w=(1-s,1-new_h*s,1) if phase=='new' else (1,1,1-s)
        pn,WA=select(pz,F,w)
        qn,WL=select(qz,F,(1-load,1,1))
        rows.append(dict(gen=t+1,phase=phase,p_A_zygote=pz,p_A_after=pn,q_d_zygote=qz,q_d_after=qn,W_adapt=WA,W_load=WL,W=WA*WL,dd=geno(qz,F)[0]))
        p,q=pn,qn
    return rows

STRATEGIES={'family_closed':(.0625,0,.8),'unrelated_local_closed':(0,0,.8),'unrelated_local_flow':(0,.1,.8),'unrelated_cross_ecology':(0,.1,.2)}

def logmean(rows):
    return math.exp(sum(math.log(r['W']) for r in rows)/len(rows))

def summarize(rows):
    return dict(p10=rows[9]['p_A_after'],W10=rows[9]['W'],W11=rows[10]['W'],W20=rows[19]['W'],W40=rows[-1]['W'],p40=rows[-1]['p_A_after'],GMold=logmean(rows[:10]),GMnew=logmean(rows[10:]),GMall=logmean(rows),dd1=rows[0]['dd'],recover=next((r['gen']-10 for r in rows[10:] if r['W']>=.9),None))

def write(path, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    # invariants, analytical special cases, identical parameter reproducibility
    for p in (0,.05,.5,.8,1):
        for F in (0,.0625,.125):
            g=geno(p,F); assert abs(sum(g)-1)<1e-12
            assert abs(g[0]+g[1]/2-p)<1e-12
            assert min(g)>=-1e-12
            pn,W=select(p,F,(1,1,1));assert abs(pn-p)<1e-12 and abs(W-1)<1e-12
    assert geno(.05,.0625)[0]>geno(.05,0)[0]
    assert run(0,0,.2)==run(0,0,.8)
    assert run(.0625,0,.8)==run(.0625,0,.8)
    rows=[]; summaries=[]
    for name,args in STRATEGIES.items():
        for shift in (False,True):
            rr=run(*args,shift=shift)
            rows += [dict(strategy=name,shift=shift,**r) for r in rr]
            summaries.append(dict(strategy=name,shift=shift,**summarize(rr)))
    sweep=[]
    for F in (0,.03125,.0625,.125):
        for m in (0,.025,.05,.1,.2):
            for p_ext in (.05,.2,.5,.8,.95):
                for s in (.05,.1,.2,.4):
                    for q0 in (.01,.05,.1):
                        for shift in (False,True):
                            rr=run(F,m,p_ext,shift=shift,s=s,q0=q0)
                            sweep.append(dict(F=F,m=m,p_ext=p_ext,s=s,q0=q0,shift=shift,**summarize(rr)))
    root=Path(__file__).resolve().parent
    write(root/'trajectories.csv',rows);write(root/'summary.csv',summaries);write(root/'sensitivity.csv',sweep)
    for r in summaries: print(r)
    print('sweep rows',len(sweep))
    timing=[]
    for old in range(1,40):
        for new_h in (0,.5,1):
            for name,args in STRATEGIES.items():
                rr=run(*args,old=old,new=40-old,new_h=new_h)
                timing.append(dict(old_generations=old,new_generations=40-old,new_h=new_h,strategy=name,GMall=logmean(rr),Wfinal=rr[-1]['W'],p_final=rr[-1]['p_A_after']))
    write(root/'timing.csv',timing)
    for h in (0,.5,1):
        for a,b in [('unrelated_cross_ecology','unrelated_local_flow'),('family_closed','unrelated_local_closed')]:
            diffs=[]
            for old in range(1,40):
                da=next(r['GMall'] for r in timing if r['old_generations']==old and r['new_h']==h and r['strategy']==a)
                db=next(r['GMall'] for r in timing if r['old_generations']==old and r['new_h']==h and r['strategy']==b)
                diffs.append((old,da-db))
            print('h',h,a,'minus',b,'positive old durations',[i for i,v in diffs if v>0], 'at old=10',diffs[9])
    # Paired comparisons F=0, m=.1, different migrant allele frequency .2 vs .8.
    for shift in (False,True):
        d=[]; df=[]
        for s in (.05,.1,.2,.4):
            for q in (.01,.05,.1):
                a=summarize(run(0,.1,.2,shift=shift,s=s,q0=q))
                b=summarize(run(0,.1,.8,shift=shift,s=s,q0=q))
                d.append(a['GMall']-b['GMall'])
                c=summarize(run(.0625,0,.8,shift=shift,s=s,q0=q))
                e=summarize(run(0,0,.8,shift=shift,s=s,q0=q))
                df.append(c['GMall']-e['GMall'])
        print('shift',shift,'cross minus same',sum(x>0 for x in d), min(d),max(d),'F minus no F',sum(x>0 for x in df),min(df),max(df))

if __name__=='__main__': main()
