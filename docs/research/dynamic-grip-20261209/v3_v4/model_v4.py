"""Exploratory contact hydration/film sensitivity over the v3 grip model.
All friction curves and time/force coefficients are illustrative, NOT phone measurements.
Run: python model_v4.py (writes results.csv in this directory).
"""
import csv
import math
from pathlib import Path
from itertools import product
import model_v3 as v3

# mu_dry, hydration gain, mu_film: effective friction proxies, not measured.
FRONT = (.35, .95, .25)
GLASS = (.35, .95, .25)
STEEL = (.35, .70, .20)
RESIN_WEAK = (.65, .15, .45)
RESIN_STRONG = (.65, .95, .45)
PROFILES = [('iPhone X','glass/steel',GLASS,STEEL),
            ('Pixel 5','weak hydration response',RESIN_WEAK,RESIN_WEAK),
            ('Pixel 5','strong hydration response',RESIN_STRONG,RESIN_STRONG)]
# Illustrative duty cycles, relaxation constants; not fitted to phone users.
DUTY = {'front': .08, 'back': .98, 'side': .85}
TAU_ON, TAU_OFF = 20., 10.


def hydration(t, duty, initial=0.):
    """Averaged first-order hydration state, 0 <= h <= 1."""
    a = duty/TAU_ON
    b = (1-duty)/TAU_OFF
    steady = a/(a+b)
    return steady+(initial-steady)*math.exp(-(a+b)*t)


def mu(params,h,film):
    dry,gain,wet=params
    return (1-film)*(dry+gain*h)+film*wet


def run(name,profile,back,side,t,back_film,side_film,front_film,k):
    # Film coverage is an independent scenario, not a prediction of sweat output.
    hf,hb,hs=(hydration(t,DUTY[key]) for key in ('front','back','side'))
    mf,mb,ms=(mu(FRONT,hf,front_film),mu(back,hb,back_film),mu(side,hs,side_film))
    phone=v3.PHONES[name]
    reserve,tau=v3.torque(phone,mb,ms)
    # Optional extra release-time hypothesis: pure normal taps have no such penalty (k=0).
    # The absolute screen friction is not a direct measured thumb-drag or error model.
    penalty=k*max(0.,mf-FRONT[0])
    old=v3.DWELL
    try:
        v3.DWELL=old+penalty
        r=v3.run(phone,mb,ms,alt=.6)
    finally:
        v3.DWELL=old
    return dict(phone=name,profile=profile,time_s=t,back_film=back_film,side_film=side_film,front_film=front_film,
                release_ms_per_mu=1000*k,h_front=hf,h_back=hb,h_side=hs,mu_front=mf,mu_back=mb,mu_side=ms,
                reserve_N=reserve,torque_mNm=1000*tau,release_penalty_ms=1000*penalty,
                status='modeled' if r is not None else 'pivot_budget_failed',**(dict((key,r[key]) for key in ('fixed_WPM','dynamic_WPM','mean_abs_roll_deg','mean_abs_yaw_deg')) if r else {}))


def tests():
    assert hydration(0,.98)==0
    assert hydration(60,.98)>hydration(60,.08)
    assert hydration(1e4,1)==1 and hydration(1e4,0)==0
    assert 0<=hydration(100,.85)<=1
    assert mu(GLASS,0,0)==GLASS[0] and mu(GLASS,1,1)==GLASS[2]
    assert mu(GLASS,.8,0)>mu(GLASS,.8,.8)
    assert mu(RESIN_STRONG,.8,0)>mu(RESIN_WEAK,.8,0)
    assert v3.torque(v3.PHONES['iPhone X'],.8,.9)[1]<=v3.torque(v3.PHONES['iPhone X'],.8,.3)[1]
    x0=run(*PROFILES[0],60,0,0,0,0)
    x1=run(*PROFILES[0],60,0,0,0,.006)
    assert x0['dynamic_WPM']>=x1['dynamic_WPM']-1e-10
    assert x0['status']=='modeled'
    assert run(*PROFILES[0],0,0,0,0,0)['status']=='modeled' # dry .35 barely exceeds half-gravity assumption
    print('v4 self-tests passed')


def main():
    v3.tests()
    tests()
    rows=[]
    for (name,profile,back,side),(t,bf,sf,ff,k) in product(PROFILES,product((0,5,20,60,180),(0,.8),(0,.8),(0,.8),(0,.006))):
        rows.append(run(name,profile,back,side,t,bf,sf,ff,k))
    for r in rows:
        if r['status']=='modeled':
            assert r['dynamic_WPM']>=r['fixed_WPM']-1e-9
        else:
            assert r['reserve_N']<0
    fields=list(dict.fromkeys(key for row in rows for key in row))
    out=Path(__file__).with_name('results.csv')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    print(len(rows),'cases;',sum(r['status']=='modeled' for r in rows),'pass assumed support budget')
    for r in rows:
        if r['release_ms_per_mu']==6 and r['front_film']==0 and r['time_s'] in (0,20,60) and r['back_film']==r['side_film']:
            print(r['phone'],r['profile'],r['time_s'],r['back_film'],{key:round(r[key],3) for key in ('mu_front','mu_back','mu_side','reserve_N','torque_mNm','dynamic_WPM') if key in r},r['status'])

if __name__=='__main__':main()
