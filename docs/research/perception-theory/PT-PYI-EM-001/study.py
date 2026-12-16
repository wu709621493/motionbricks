"""Excuse Me / PT-PYI-EM-001 v0.1, 2026-12-16. No participant data.
Reanalyse published grouped counts separately from deterministic counterexamples.
Run python3 -B engine/build.py and then python3 -B study.py --out results
"""
from pathlib import Path
import argparse, csv, json, sys, math, itertools
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'engine'))
from verify import verify
import pyignite

def emit(dest,rows):
    with dest.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:format(v,'.10g') if isinstance(v,(float,np.floating)) else v for k,v in r.items()})

def entropy(x):
    a=np.array(x,np.float64).ravel()
    if np.any(a<0) or a.sum()<=0: raise ValueError("Invalid weights")
    p=a[a>0]/a.sum()
    return float(-np.sum(p*np.log2(p)))

def joint_stats(m):
    # Rows are contexts, columns are signals. Accuracy is in-table, not generalization.
    n=m.sum()
    h=entropy(m.sum(1))
    hc=entropy(m)-entropy(m.sum(0))
    a=m.sum(1).max()/n
    b=m.max(0).sum()/n
    return dict(n=int(n),context_H_bits=h,H_given_signal_bits=hc,MI_bits=h-hc,
                majority_accuracy=a,with_signal_accuracy=b,accuracy_gain_pp=100*(b-a))

def corpus(out,check):
    with (HERE/'inputs/bnc_3_3.csv').open(encoding='utf8') as f:
        data=list(csv.DictReader(f))
    n=np.array([int(r['total']) for r in data])
    x=np.array([int(r['excuse']) for r in data])
    code=np.array([r['code'] for r in data])
    check('published_margins',len(n)==10 and n.sum()==3069 and x.sum()==320 and np.all(n>=x))
    table=np.stack([x,n-x],axis=1)
    check('focal_counts',table[code=='request'].tolist()==[[77,44]] and table[code=='gaffe'].tolist()==[[84,71]])
    emit(out/'corpus_conditional.csv',[dict(**r,other=int(t-v),p_excuse_given_context=v/t,
        p_context_given_excuse=v/x.sum(),p_context_given_other=(t-v)/(n.sum()-x.sum()))
        for r,t,v in zip(data,n,x)])
    masks={'all':np.full(len(n),True),'identified':code!='unknown',
           'gaffe_and_request':np.isin(code,['request','gaffe'])}
    # Probe selection effects, including deletion of each row.
    masks.update({'omit_'+c:code!=c for c in code})
    stats=[dict(case=k,**joint_stats(table[mask])) for k,mask in masks.items()]
    check('two_context_accuracy',stats[2]['accuracy_gain_pp']==0 and stats[2]['MI_bits']>0)
    check('mutual_information_bounds',all(-1e-10<=s['MI_bits']<=1 for s in stats))
    check('conditional_probability_sums',np.allclose((table/table.sum(0)).sum(0),1))
    emit(out/'corpus_ablation.csv',stats)

def native_timing(backend):
    # x = [p*B*g, p*B*d, p*B, c]. Hidden preactivations are ±z, ±(z-pB), c.
    # z = pB*(g-d)/0.8. Positive part from LeakyReLU L using
    # [L(z)+a*L(-z)]/(1-a*a). Projection outputs potential saving and net.
    a=.01
    w=np.array([[1.25,-1.25,0,0],[-1.25,1.25,0,0],[1.25,-1.25,-1,0],
                [-1.25,1.25,1,0],[0,0,0,1]],dtype='f')
    t=1/(1-a*a)
    v=np.array([[t,a*t,-t,-a*t,0],[t,a*t,-t,-a*t,-1]],dtype='f')
    return pyignite.FCBlock([(w,np.zeros(5,'f')),(v,np.zeros(2,'f'))],backend=backend)

def timing(out,check):
    models={b:native_timing(b) for b in ('fused','scalar','numpy')}
    err={k:0.0 for k in models}
    rows=[]; selected=[]
    # All Cartesian products, no probability measure over human parameters.
    gp=np.arange(41)/20
    d,p,B,c=np.array(list(itertools.product(np.arange(11)/10,np.arange(11)/10,
                     np.arange(11)/5,np.arange(11)/10))).T.copy()
    prev=None; mono=True; eq=True; sign=True
    for g in gp:
        x=np.column_stack([p*B*g,p*B*d,p*B,c]).astype('f')
        s=p*B*np.clip((g-d)/.8,0,1)
        ref=np.stack([s,s-c],axis=1)
        y=models['fused'](x)
        eq &= np.array_equal(y,models['fused'](x))
        for b,model in models.items():
            pred=y if b=='fused' else model(x)
            err[b]=max(err[b],float(np.abs(pred-ref).max()))
        # Do not let float32 cancellation assign a false sign to mathematical ties.
        gain=y[:,1].astype(float)
        labels=lambda v:(v>2e-6).astype(int)-(v< -2e-6).astype(int)
        sign &= np.array_equal(labels(gain),labels(ref[:,1]))
        if prev is not None: mono &= bool(np.all(gain>=prev-2e-6))
        prev=gain
        l=labels(gain)
        rows.append(dict(g_s=g,n=len(d),positive=int(sum(l==1)),tie=int(sum(l==0)),negative=int(sum(l==-1))))
        for name,delay,prob,maxloss,cost in [('base',.2,.8,1,.2),('slow',.6,.8,1,.2),
                 ('expensive',.2,.8,1,.5),('no_signal',.2,0,1,.2),('no_cost',.2,.8,1,0),
                 ('no_avoidable_loss',.2,.8,0,.2),('low_reach',.2,.2,1,.2)]:
            i,=np.flatnonzero((d==delay)&(p==prob)&(B==maxloss)&(c==cost))
            w=max(0,min(1,(g-delay)/.8))
            exp_gain=prob*maxloss*(1-math.exp(-max(g-delay,0)/.8))-cost
            step_gain=prob*maxloss*int(g>=delay+.8-1e-9)-cost
            selected.append(dict(case=name,g_s=g,d_s=delay,p=prob,B_s=maxloss,c_s=cost,
                       readiness=w,fused_gain_s=round(float(gain[i]),6),reference_gain_s=ref[i,1],
                       exponential_gain_s=exp_gain,step_gain_s=step_gain))
    check('timing_grid_size',sum(r['n'] for r in rows)==600281)
    check('partition',all(r['n']==sum(r[k] for k in ('positive','negative','tie')) for r in rows))
    check('repeat_native_fused',eq)
    check('monotone_under_assumptions',mono)
    check('timing_signs_vs_fp64',sign)
    check('three_backends_max_abs_error_lt_2e-6',max(err.values())<2e-6)
    anchors=[r['fused_gain_s'] for r in selected if r['case']=='base' and r['g_s'] in (.2,.4,.6,1)]
    check('timing_break_even_and_plateau',np.allclose(anchors,[-.2,0,.2,.6],atol=2e-6))
    check('null_cases',all(abs(r['fused_gain_s']+.2)<2e-6 for r in selected if r['case'] in ('no_signal','no_avoidable_loss')))
    emit(out/'timing_sweep.csv',rows)
    emit(out/'timing_profiles.csv',selected)
    return err

def refusal(out,check):
    # Synthetic 100-trial tables [yes-pass, yes-wait, no-pass, no-wait].
    cells=np.array([[50-k,k,k,50-k] for k in range(51)],dtype='f')
    # Project nonnegative cell counts to pass/wait totals and both conditional rates.
    w=np.array([[1,0,1,0],[0,1,0,1],[0,0,1,0],[1,0,0,0]],dtype='f')
    model=pyignite.FCBlock([(w,np.zeros(4,'f')),(np.diag(np.array([.01,.01,.02,.02],dtype='f')),np.zeros(4,'f'))],backend='fused')
    output=model(cells)
    rows=[]
    for k,(xy,r) in enumerate(zip(cells,output)):
        yp,yw,npas,nw=map(int,xy)
        info=joint_stats(xy.reshape(2,2))['MI_bits']
        rows.append(dict(k=k,yes_pass=yp,yes_wait=yw,no_pass=npas,no_wait=nw,
              p_pass=round(float(r[0]),6),p_wait=round(float(r[1]),6),p_pass_given_no=round(float(r[2]),6),
              p_pass_given_yes=round(float(r[3]),6),direction=round(float(r[3]-r[2]),6),MI_bits=info))
    check('joint_marginals',all(r['p_pass']==r['p_wait']==.5 for r in rows))
    check('reply_action_directions',all(abs(r['direction']-(1-r['k']/25))<1e-6 for r in rows))
    check('MI_analytic',all(abs(1-entropy([r['k'],50-r['k']])-r['MI_bits'])<1e-12 for r in rows))
    check('MI_endpoints',np.allclose([rows[k]['MI_bits'] for k in (0,25,50)],[1,0,1]))
    emit(out/'reply_action.csv',rows)
    # Hidden objection: all detected objections genuine; no false positives.
    hidden=[]
    for unwilling in [4,5,8,10,16,20,25,40,50,80,100]:
        q=4/unwilling
        hidden.append(dict(trials=100,unwilling=unwilling,p_raise_given_unwilling=q,raised=4,
                   unwilling_silent=unwilling-4,p_unwilling_given_silent=(unwilling-4)/96))
    check('identical_objection_logs',all(abs(r['unwilling']*r['p_raise_given_unwilling']-4)<1e-9 for r in hidden))
    emit(out/'silent.csv',hidden)

def run(out):
    passed=[]
    def check(name,ok):
        if not ok: raise AssertionError(name)
        passed.append(name)
    out.mkdir(parents=True,exist_ok=True)
    smoke=verify()
    check('pinned_pyignite_0_2_0',smoke['version']=='0.2.0' and smoke['source_checksums_verified']==6)
    corpus(out,check); errors=timing(out,check); refusal(out,check)
    data={'id':'PT-PYI-EM-001','version':'0.1','source':'published counts and synthetic only',
          'smoke':smoke,'timing_rows':600281,'timing_max_abs_err_seconds':errors,
          'checks_passed':len(passed),'checks':passed}
    (out/'validation.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(data,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=HERE/'results')
    run(parser.parse_args().out)
