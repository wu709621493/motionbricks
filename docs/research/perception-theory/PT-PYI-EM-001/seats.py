"""PT-PYI-EM-001 v0.2. Group means only. Synthetic witnesses are NOT participant data.
MotionBricks PyIgnite verifies the joint ordinal indicator for all 4^4 profiles and
counts weighted witnesses. Exact arithmetic gives an outer bound. Optional MILP check.
"""
import argparse, csv, json, itertools
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
from study import pyignite, verify, emit, HERE
def read(n):
    with open(HERE/'inputs'/n,encoding='utf8') as f:
        return list(csv.DictReader(f))

def totals(label,n):
    def rounded(i):
        return (Decimal(i)/n).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
    a=[i for i in range(n,4*n+1) if rounded(i)==Decimal(label)]
    if len(a)!=1: raise ValueError("Not a unique sum under stated assumptions")
    return a[0]

def model(backend):
    # Integer d in [-3,3]. 1[d>0]=(L(d)-L(d-1)-.01)/.99.
    # Then 1[both]=1[b1+b2-1>0]. No training, no language inference.
    w=np.array([[1,-1,0,0],[1,-1,0,0],[0,0,1,-1],[0,0,1,-1]],'f')
    t=np.array([1,-1,1,-1],'f')/.99
    return pyignite.FCBlock([(w,np.array([0,-1,0,-1],'f')),
        (np.stack([t,t]),np.array([-1-.02/.99,-2-.02/.99],'f')),
        (np.array([[1,-1]],'f')/.99,np.array([-.01/.99],'f'))],backend=backend)

def main(out,solve):
    out.mkdir(exist_ok=True,parents=True)
    smoke=verify()
    if smoke['version']!='0.2.0':raise ValueError('Wrong engine')
    profiles=list(itertools.product(range(1,5),repeat=4))
    x=np.array(profiles,dtype=np.int64)
    direct=np.array([int(a>b and c>d) for a,b,c,d in profiles])
    assertions=[]
    def test(k,ok):
        if not ok:raise AssertionError(k)
        assertions.append(k)
    errors={}
    for k in ('scalar','numpy','fused'):
        op=model(k)
        y=op(x.astype('f')).ravel()
        errors[k]=float(np.max(np.abs(y-direct)))
        test(k+'_all_256',errors[k]<1e-5 and np.array_equal(y>.5,direct))
        test(k+'_repeat',np.array_equal(y,op(x.astype('f')).ravel()))
    both=(y>.5).astype(int)
    test('positive_profiles',int(both.sum())==36)
    wit=read('constructed_witnesses.csv')
    result=[]; endpoints=[]
    for row in read('seat_means.csv'):
        seat=row['seat'];n=int(row['n'])
        d={k:totals(row[k],n) for k in list(row)[2:]}
        target=[d[k] for k in ('comfortable_voice','comfortable_leave','sorry_voice','sorry_leave')]
        dx,dy=target[0]-target[1],target[2]-target[3]
        # If m people increase on both items each sum difference is at least m-3(n-m).
        hi=min(n,(dx+3*n)//4,(dy+3*n)//4)
        lo=0
        result.append(dict(seat=seat,n=n,**{k+'_sum':v for k,v in d.items()},
              delta_comfort_from_printed=float(Decimal(row['comfortable_voice'])-Decimal(row['comfortable_leave'])),
              delta_sorry_from_printed=float(Decimal(row['sorry_voice'])-Decimal(row['sorry_leave'])),
              assumed_comfort_total_change=dx,assumed_sorry_total_change=dy,lower=lo,upper=hi))
        for name,ext in (('min',lo),('max',hi)):
            freq=np.zeros(len(x),dtype=int)
            for r in wit:
                if r['seat']==seat and r['extreme']==name:
                    i=profiles.index(tuple(map(int,list(r.values())[2:6])))
                    freq[i]+=int(r['synthetic_count'])
            test(seat+name+'_synthetic_n',freq.sum()==n and freq.min()>=0)
            test(seat+name+'_all_four_sums',np.array_equal(freq@x,target))
            test(seat+name+'_attainment',freq@both==ext)
            endpoints.append(dict(seat=seat,extreme=name,synthetic_n=int(freq.sum()),
                  comfort_voice_sum=target[0],comfort_leave_sum=target[1],sorry_voice_sum=target[2],sorry_leave_sum=target[3],
                  both_increased=int(freq@both)))
            if solve:
                from scipy.optimize import Bounds,LinearConstraint,milp
                A=np.column_stack((np.ones(len(x)),x)).T
                right=[n]+target; sign=1 if name=='min' else -1
                s=milp(sign*direct,integrality=1,bounds=Bounds(0,n),
                       constraints=LinearConstraint(A,right,right),options={'mip_rel_gap':0.})
                if not s.success or abs(s.fun*sign-ext)>1e-6:raise AssertionError('MILP failed')
                print('MILP confirmed',seat,name,ext)
    emit(out/'seat_bounds.csv',result);emit(out/'synthetic_endpoints.csv',endpoints)
    status={'id':'PT-PYI-EM-001','version':'0.2','profiles':len(x),'engine':smoke['version'],
            'note':'Conditional on n=98 complete unweighted paired integer ratings, 4 rounded means only per seat. Not observed counts.',
            'errors':errors,'n_checks':len(assertions),'checks':assertions}
    (out/'seat_validation.json').write_text(json.dumps(status,indent=2)+'\n')
    print('checked',len(assertions),'maximum indicator error',max(errors.values()))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=HERE/'results')
    parser.add_argument('--solve',action='store_true',help='additional SciPy MILP verification')
    args=parser.parse_args()
    main(args.out,args.solve)
