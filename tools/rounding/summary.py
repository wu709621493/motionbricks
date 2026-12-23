"""Describe paired changes within ONE prespecified outcome family."""
import json
import sys


def summarize(rows):
    if not rows or len({(r['kind'],r['op'],r['cutoff']) for r in rows})!=1:
        raise ValueError('provide one comparable group with a common rule')
    paired=[r for r in rows if r['path_matches'] is True]
    gain=sum(r['direction']=='gain' for r in paired)
    loss=sum(r['direction']=='loss' for r in paired)
    return dict(n=len(rows),missing_raw=sum(not r['raw'] for r in rows),
                incompatible_path=sum(r['path_matches'] is False for r in rows),
                paired=len(paired),gain=gain,loss=loss,
                net_percentage_points=100*(gain-loss)/len(paired) if paired else None,
                contradicted_claims=sum(r['status']=='CONTRADICTED' for r in rows),
                explained_conflicts=sum(r['rounding_explains_conflict'] for r in rows))


if __name__=='__main__':
    with open(sys.argv[1]) as f:
        print(json.dumps(summarize(json.load(f)),indent=2))
