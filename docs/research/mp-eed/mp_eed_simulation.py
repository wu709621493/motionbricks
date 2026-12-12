"""MP-EED v0.1: synthetic narrowband EEG engineering benchmark, NOT clinical.
Run: python mp_eed_simulation.py
Requires NumPy. Outputs CSV alongside script. No patient data or stimulation.
"""
import csv
from pathlib import Path
import numpy as np

SEED = 20261212
TRIALS = 24
N_FIT, N_CAL, N_TEST = 2000, 3000, 4000
CHANNELS = (32, 64, 128, 256)
SCENARIOS = ('null', 'amplitude_loss', 'phase_shift', 'phase_jitter', 'baseline_shift')
METHODS = ('coherent', 'phase', 'dual')

def rms(x):
    x = x - x.mean()
    return x / np.sqrt(np.mean(x*x))

def geometry(n, gain, corr):
    # Toy smooth topographies, not a physical head model or electrode montage.
    k = np.arange(n) + .5
    z = 1 - 2*k/n
    theta = np.pi*(3-np.sqrt(5))*k
    x, y = np.sqrt(1-z*z)*np.cos(theta), np.sqrt(1-z*z)*np.sin(theta)
    u = rms(x + .35*y + .45*x*z)
    v = rms(.35*x + y - .25*z + .3*y*z)
    b = np.column_stack([rms(.9*u + .35*z), rms(.8*v + .45*x*y), rms(x*y + .5*z)])
    A = np.column_stack([gain*u, v])
    C = .8**2*np.eye(n) + corr**2*(b @ b.T) # per real/imaginary quadrature
    CA = np.linalg.solve(C, A)
    W = np.linalg.solve(A.T @ CA, CA.T)
    Q = W @ C @ W.T
    return A, b, C, W, Q

def source_trials(rng, count, scenario):
    # Individual variability plus trial-to-trial phase variation.
    amp = np.exp(rng.normal(0, .09, (count, 1)))
    reference_amp = 1.5*np.exp(rng.normal(0, .06, (count, 1)))
    offset = rng.normal(0, .075, (count, 1))
    global_phase = rng.normal(0, .2, (count, TRIALS))
    phase = offset + rng.normal(0, .10, (count, TRIALS))
    if scenario == 'amplitude_loss': amp *= .80
    if scenario == 'phase_shift': phase += .22
    if scenario == 'phase_jitter': phase += rng.normal(0, .42, (count, TRIALS))
    # Negative control: nuisance-only cohort shift, same non-tumor origin.
    if scenario == 'baseline_shift': amp *= .90; phase += .10
    u = amp * np.exp(1j*(global_phase + phase))
    v = reference_amp * np.exp(1j*global_phase)
    return np.stack([u, v], axis=-1)

def project_trials(rng, count, scenario, Q):
    # Exact distribution of linear GLS output under our Gaussian sensor model.
    # Avoids allocating all channel-by-trial arrays for the full Monte Carlo run.
    s = source_trials(rng, count, scenario)
    L = np.linalg.cholesky(Q)
    noise = (rng.normal(size=s.shape)+1j*rng.normal(size=s.shape)) @ L.T
    return s + noise

def features(s):
    # Estimate relative phase using the reference source, preserving quadrature.
    q = s[...,0]*np.exp(-1j*np.angle(s[...,1]))
    return np.column_stack([q.real.mean(1), q.imag.mean(1), q.imag.std(1, ddof=1)])

def scores(f, center, scale):
    z = (f-center)/scale
    coherent = np.abs(z[:,0])
    phase = np.maximum(np.abs(z[:,1]), z[:,2])
    return np.column_stack([coherent, phase, np.maximum(coherent,phase)])

def verify_sensor_model():
    rng = np.random.default_rng(SEED+1)
    n, gain, corr = 64, .35, .35
    A,b,C,W,Q = geometry(n,gain,corr)
    assert np.allclose(W @ A, np.eye(2), atol=1e-10)
    # Direct full-sensor simulation, including correlated Gaussian background.
    s = source_trials(rng, 500, 'null')
    shape = s.shape[:-1]
    e = .8*(rng.normal(size=(*shape,n))+1j*rng.normal(size=(*shape,n)))
    h = corr*(rng.normal(size=(*shape,3))+1j*rng.normal(size=(*shape,3)))
    y = s @ A.T + e + h @ b.T
    out = y @ W.T
    exact = s + e @ W.T + h @ (W @ b).T
    err = np.max(np.abs(out-exact))
    assert err < 1e-10
    residual = (out-s).real.reshape(-1,2)
    empirical = np.cov(residual, rowvar=False)
    cov_error = np.linalg.norm(empirical-Q)/np.linalg.norm(Q)
    assert cov_error < .06
    print('Direct sensor equivalence max error:', err, 'relative covariance error:', cov_error)

def run():
    verify_sensor_model()
    rows = []
    for n in CHANNELS:
        for corr in (.06,.35):
            for gain in (1.,.35):
                rng = np.random.default_rng(np.random.SeedSequence([SEED,n,int(corr*100),int(gain*100)]))
                A,b,C,W,Q = geometry(n,gain,corr)
                fit = features(project_trials(rng,N_FIT,'null',Q))
                center, scale = fit.mean(0),fit.std(0,ddof=1)
                cal = scores(features(project_trials(rng,N_CAL,'null',Q)),center,scale)
                thresholds = np.quantile(cal,.95,axis=0,method='higher')
                for scenario in SCENARIOS:
                    test = scores(features(project_trials(rng,N_TEST,scenario,Q)),center,scale)
                    for j,m in enumerate(METHODS):
                        positives = int(np.sum(test[:,j] > thresholds[j]))
                        rows.append(dict(channels=n,structured_noise_sd=corr,target_gain=gain,
                                         scenario=scenario,method=m,n=N_TEST,positives=positives,
                                         rate=positives/N_TEST,threshold=thresholds[j]))
    path = Path(__file__).with_name('mp_eed_results.csv')
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    for n,corr,gain in [(32,.06,1),(64,.06,1),(128,.06,1),(256,.06,1),(32,.35,.35),(64,.35,.35),(128,.35,.35),(256,.35,.35)]:
        print(n,corr,gain)
        for s in SCENARIOS:
            print(s, ' '.join(f"{100*r['rate']:.1f}" for r in rows if (r['channels'],r['structured_noise_sd'],r['target_gain'],r['scenario'])==(n,corr,gain,s)))
    print('Saved',path)

if __name__=='__main__': run()
