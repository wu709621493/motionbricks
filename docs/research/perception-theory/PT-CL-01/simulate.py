import csv, itertools
import numpy as np, pyignite as pi
# P progress, D dependence, V relative value. Review if D and V.
x=np.array(list(itertools.product([0,1],repeat=3)))
y=x[:,1]*x[:,2]
def h(p):
    p=p[p>0]
    return -sum(p*np.log2(p))
def channel(e):
    a=np.where(x[:,None,:]==x[None,:,:],1-np.array(e),e).prod(2)
    return a
out=[]
for prior in ('uniform','linked','rare','progress_proxy'):
    w={'uniform':np.ones(8),'linked':np.where(x[:,1]==x[:,2],4,1),
       'rare':np.where(y,1,6),'progress_proxy':np.where(x[:,0]==y,9,1)}[prior]
    w=w/w.sum()
    joint=np.stack([w*(y==i) for i in range(2)])
    hy=h(joint.sum(1))
    for error in (0,.05,.1,.2,.3,.5):
        for rounds in (1,2,4,8):
            for label in ['P','PD','PV','PDV']:
                e=[error if c in label else .5 for c in 'PDV']
                a=channel(e)
                layer=(a.T.astype('f'),np.zeros(8,'f'))
                # nonnegative state probabilities, ReLU is identity
                model=pi.FCBlock([layer]*rounds+[(np.eye(8,dtype='f'),np.zeros(8,'f'))],backend='fused')
                j=model(joint.astype('f')).astype(float)
                ref=joint@channel([(1-(1-2*t)**rounds)/2 for t in e])
                assert np.max(abs(j-ref))<2e-6
                j/=j.sum()
                loss=h(j)-h(j.sum(0))
                assert -1e-5<=loss<=hy+1e-5
                out.append([prior,error,rounds,label,hy,loss,hy-loss,j.min(0).sum()])
with open('results.csv','w') as f:
    writer=csv.writer(f)
    writer.writerow('prior flip rounds fields H_target conditional_bits mutual_bits bayes_error'.split())
    writer.writerows(out)
print(pi.__version__,len(out))
for r in out:
    if r[1]==.1 and (r[2]==1 or r[0]=='uniform' and r[3]=='PDV'):print(*r[:4],*(round(t,4) for t in r[4:]))
