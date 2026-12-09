"""Exploratory rear-index-pivot typing model; no measured phone friction or human limit.
Python 3 standard library only. Units SI except degrees and output milliseconds.
"""
import csv, math, itertools
from pathlib import Path

PHONES = {'iPhone X': (.174,.0709,.1436,.0077,1125,458),
          'Pixel 5': (.151,.0704,.1447,.0080,1080,432)}
ANGLES=range(-8,9)
# Effective sliding fraction for side contacts, not a measured friction coefficient.
NB,NS,RDRIVE,TAUMAX,GRAVITY_SHARE=2.5,2.0,.025,.018,.5
SLIDE=.10
A,V,H=6.0,.25,.005  # hypothetical acceleration, speed cap and hover height
DWELL,PREP,DEVICE_FLOOR=.025,.035,.045
SIGMA,Q=.0012,.10

def geometry(phone):
    m,w,l,t,px,ppi=phone
    p=.0254*px/ppi/10
    # Uniform cuboid, pivot at rear centre: yaw normal, roll along longitudinal axis.
    return p, m*(w*w+l*l)/12, m*(w*w+t*t)/12+m*(t/2)**2

def transform(x,y,z,a,b):
    a,b=map(math.radians,(a,b))
    u=x*math.cos(b)+z*math.sin(b)
    return u*math.cos(a)-y*math.sin(a),u*math.sin(a)+y*math.cos(a),-x*math.sin(b)+z*math.cos(b)

def torque(phone,mu_b,mu_s,slide=SLIDE):
    m,w,*_=phone
    reserve=mu_b*NB-GRAVITY_SHARE*m*9.81
    # Scalar conservative friction budget for rear contact; no slip if reserve >= 0.
    # Side friction subtracts only effective sliding drag; rolling/traction not drag.
    return reserve,max(0,min(TAUMAX,RDRIVE*max(0,reserve))-slide*mu_s*NS*w/2)

def travel(d,a=A,v=V):
    # Time for one rest-to-rest straight movement; peak v is capped.
    if d<=v*v/a: return 2*math.sqrt(d/a),math.sqrt(d*a)
    return d/v+v/a,v

def reversal(a,b,iy,ir,tau):
    # From mirrored prior pose (-a,-b) to current pose. Common effective torque budget.
    # Component inertia-angle products combine in Euclidean torque norm.
    moment=math.hypot(iy*abs(math.radians(2*a)),ir*abs(math.radians(2*b)))
    return 0 if moment==0 else (2*math.sqrt(moment/tau) if tau>0 else math.inf)

def candidate(phone,d,p,iy,ir,tau,a,b,alt,acc=A,v=V,h=H):
    t=phone[3]; x=3*p-d; y=.035
    goal=transform(x,y,t,a,b)
    r=math.dist((3*p,y,t+h),goal)
    tmove,peak=travel(r,acc,v)
    cycle=2*tmove+DWELL+PREP
    rot=reversal(a,b,iy,ir,tau)
    # Independent preparation while the other thumb types; phone motion is shared.
    i_alt=max(cycle/2,rot+DWELL,DEVICE_FLOOR)
    i_same=max(cycle,DEVICE_FLOOR)
    iki=alt*i_alt+(1-alt)*i_same
    jitter=Q*math.hypot(math.hypot(x,y)*math.radians(a),math.hypot(x,t)*math.radians(b))
    sigma=math.hypot(SIGMA,jitter)
    error=math.erfc(p/(2*math.sqrt(2)*sigma))
    # Approximate 2 extra actions per error, same mean interval; optimistic.
    effective=iki*(1+2*error)
    return effective,iki,a,b,peak,rot,error,r

def run(phone,mu_b,mu_s,alt=.6,slide=SLIDE,acc=A,v=V,h=H):
    p,iy,ir=geometry(phone); reserve,tau=torque(phone,mu_b,mu_s,slide)
    if reserve<0: return None
    fixed=[];dynamic=[]
    # Four equal-weight reach distances, symmetric left/right. No actual English corpus.
    for d in [p*z for z in (.5,1.5,2.5,3.5)]:
        def c(a,b):return candidate(phone,d,p,iy,ir,tau,a,b,alt,acc,v,h)
        f=c(0,0); best=min((c(a,b) for a,b in itertools.product(ANGLES,repeat=2)), key=lambda z:z[0]) if tau>0 else f
        fixed.append(f);dynamic.append(best)
    def mean(rows,k):return sum(r[k] for r in rows)/len(rows)
    fe,de=mean(fixed,0),mean(dynamic,0); raw=mean(dynamic,1)
    return dict(reserve_N=reserve,torque_mNm=1000*tau,fixed_WPM=12/fe,dynamic_WPM=12/de,raw_WPM=12/raw,
                keys_per_s=1/raw,thumb_peak_m_s=max(r[4] for r in dynamic),mean_abs_yaw_deg=sum(abs(r[2]) for r in dynamic)/4,
                mean_abs_roll_deg=sum(abs(r[3]) for r in dynamic)/4,mean_reversal_ms=1000*mean(dynamic,5),
                mean_error_pct=100*mean(dynamic,6),mean_reach_mm=1000*mean(dynamic,7))

def tests():
    assert transform(.01,.035,.008,0,0)==(.01,.035,.008)
    assert abs(transform(0,.035,.008,0,5)[0]-.008*math.sin(math.radians(5)))<1e-12
    for phone in PHONES.values():
        for mb,ms in itertools.product((.25,.5,.8,1.1),repeat=2):
            r=run(phone,mb,ms)
            if r is not None: assert r['dynamic_WPM']>=r['fixed_WPM']-1e-9 and r['dynamic_WPM']<=r['raw_WPM']+1e-9
        assert run(phone,.1,.5) is None
        lo=run(phone,.8,.5,alt=.6,slide=0);hi=run(phone,.8,.5,alt=.6,slide=.3)
        assert lo['dynamic_WPM']>=hi['dynamic_WPM']-1e-9
        assert reversal(0,0,1,1,0)==0
        assert run(phone,.8,.5,alt=1)['dynamic_WPM']>=run(phone,.8,.5,alt=0)['dynamic_WPM']
    print('Self-tests passed')

def main():
    tests(); rows=[]
    for name,phone in PHONES.items():
        for mb,ms,alt in itertools.product((.25,.5,.8,1.1),(.3,.6,.9),(0,.6,1)):
            r=run(phone,mb,ms,alt)
            rows.append(dict(phone=name,mu_back=mb,mu_side=ms,alternation=alt,accel_m_s2=A,velocity_cap_m_s=V,hover_mm=1000*H,slide_fraction=SLIDE,status='modeled' if r else 'pivot_budget_failed',**(r or {})))
        for acc,v in ((3,.15),(9,.35)):
            for alt in (.6,1):
                r=run(phone,.8,.6,alt,acc=acc,v=v)
                rows.append(dict(phone=name,mu_back=.8,mu_side=.6,alternation=alt,accel_m_s2=acc,velocity_cap_m_s=v,hover_mm=1000*H,slide_fraction=SLIDE,status='modeled',**r))
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with (Path(__file__).parent/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    print(len(rows),'sweep cases;',sum(r['status']=='modeled' for r in rows),'feasible under assumed contact budget')
    for row in rows:
        if row['mu_side']==.6 and row['mu_back'] in (.5,.8) and row['alternation'] in (.6,1):
            print(row['phone'],row['mu_back'],row['alternation'],row['accel_m_s2'],{k:round(row[k],3) for k in ('fixed_WPM','dynamic_WPM','raw_WPM','thumb_peak_m_s','torque_mNm','mean_abs_yaw_deg','mean_abs_roll_deg','mean_reversal_ms')})
if __name__=='__main__':main()
