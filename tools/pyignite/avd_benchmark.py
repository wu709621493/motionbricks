"""PT-PYI-AVD-001: synthetic factorial benchmark; no human data."""
from itertools import product
from statistics import mean
import json
from pathlib import Path

CUES = ('dress', 'degree_label', 'accent_label', 'meeting_room', 'odor')
WEIGHTS = dict(zip(CUES, (6, 5, 4, 3, 2)))
PROFILES = {'A':45, 'B':55, 'C':65, 'D':75}

def business_score(profile, cues, mode='decoupled'):
    if mode not in ('decoupled', 'confounded'):
        raise ValueError('unknown model')
    if set(cues) != set(CUES) or any(v not in (0,1) for v in cues.values()):
        raise ValueError('invalid cues')
    return PROFILES[profile] + (sum(WEIGHTS[k]*(cues[k]-.5) for k in CUES) if mode=='confounded' else 0)

def run():
    rows=[]
    for p in PROFILES:
        for bits in product((0,1), repeat=len(CUES)):
            c=dict(zip(CUES,bits))
            rows.append({'profile':p,'cues':c, **{m:business_score(p,c,m) for m in ('decoupled','confounded')}})
    modes={}
    for m in ('decoupled','confounded'):
        gaps={k:mean(r[m] for r in rows if r['cues'][k]==1)-mean(r[m] for r in rows if r['cues'][k]==0) for k in CUES}
        spans={p:max(r[m] for r in rows if r['profile']==p)-min(r[m] for r in rows if r['profile']==p) for p in PROFILES}
        pairs=[(a,b) for a in rows for b in rows if PROFILES[a['profile']]<PROFILES[b['profile']]]
        modes[m]={'cue_marginal_gaps':gaps,'within_profile_spans':spans,'strict_rank_reversals':sum(a[m]>b[m] for a,b in pairs),'ties':sum(a[m]==b[m] for a,b in pairs),'ordered_cross_profile_pairs':len(pairs),'profile_means':{p:mean(r[m] for r in rows if r['profile']==p) for p in PROFILES}}
    return {'study':'PT-PYI-AVD-001','data_type':'fully synthetic deterministic design, no empirical estimates','profiles':PROFILES,'illustrative_weights':WEIGHTS,'row_count':len(rows),'modes':modes,'rows':rows}

if __name__=='__main__':
    result=run()
    output=Path(__file__).with_name('synthetic_results.json')
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
