"""PT-PYI-CPLA-001: claim-scoped provenance; synthetic fixtures only."""
import json
from collections import deque
import numpy as np


def audit(records, starts):
    """Records: {paper_id: {'refs': [verified claim-relevant paper IDs],
    'roots': {dataset_id: 'support'|'challenge'|'mixed'|'neutral'},
    'unresolved': [unverified claim links]}}. Root IDs require human audit.
    Traversal is iterative. Unknown evidence is never silently classified.
    """
    starts = sorted(set(starts))
    if not starts:
        raise ValueError('at least one seed is required')
    seen, missing, unresolved, leaves = set(), set(), set(), set()
    roots, graph = {}, {}
    queue = deque(starts)
    while queue:
        p = queue.popleft()
        if p in seen:
            continue
        seen.add(p)
        if p not in records:
            missing.add(p)
            continue
        r = records[p]
        refs = sorted(set(r['refs']))
        graph[p] = refs
        unresolved.update((p, x) for x in r.get('unresolved', []))
        if not refs and not r['roots']:
            leaves.add(p)
        for root, stance in r['roots'].items():
            if stance not in {'support', 'challenge', 'mixed', 'neutral'}:
                raise ValueError('unknown evidence stance')
            roots.setdefault(root, set()).add(stance)
        queue.extend(refs)
    # Kahn traversal detects a cycle, not misconduct. Missing refs are separate.
    indegree = dict.fromkeys(graph, 0)
    for refs in graph.values():
        for q in refs:
            if q in indegree:
                indegree[q] += 1
    ready = deque(p for p, degree in indegree.items() if degree == 0)
    removed = 0
    while ready:
        p = ready.popleft()
        removed += 1
        for q in graph[p]:
            if q in indegree:
                indegree[q] -= 1
                if indegree[q] == 0:
                    ready.append(q)
    cycle = removed != len(graph)
    conflicts = sorted(k for k, v in roots.items() if len(v) > 1)
    complete = not (missing or unresolved or leaves or cycle or conflicts)
    return {'seed_count': len(starts), 'root_stances': {k: sorted(v) for k, v in sorted(roots.items())},
            'missing': sorted(missing), 'unresolved': sorted(unresolved),
            'rootless_leaves': sorted(leaves), 'cycle': cycle,
            'stance_conflicts': conflicts, 'complete': complete,
            'seed_to_root_ratio': len(starts) / len(roots) if complete and roots else None}


def coverage(a, b, gold):
    """Equal screened-record budget; gold is a finite adjudicated fixture.
    Input lists are per-record root sets, after claim relevance adjudication.
    An empty set represents an adjudicated irrelevant record, not an unknown.
    """
    if not a or len(a) != len(b) or not gold:
        raise ValueError('nonempty equal budgets and a nonempty reference set required')
    gold = set(gold)
    def one(rows):
        found = set().union(*rows)
        if not found <= gold:
            raise ValueError('reference set incomplete for this fixture')
        hits = np.array([r in found for r in sorted(gold)], dtype=bool)
        return {'unique_roots': len(found), 'recall': float(hits.mean())}
    x, y = one(a), one(b)
    return {'screened_per_arm': len(a), 'reference_roots': len(gold),
            'english_only': x, 'multilingual': y,
            'delta_percentage_points': round(100 * (y['recall'] - x['recall']), 10)}


def run():
    def doc(refs=(), roots=None, unresolved=()):
        return {'refs': list(refs), 'roots': roots or {}, 'unresolved': list(unresolved)}
    g = {'D': doc(roots={'S1': 'support'}), 'R1': doc(['D']),
         'R2': doc(['R1']), 'R3': doc(['D']), 'T': doc(roots={'S1': 'support'}),
         'I': doc(roots={'S2': 'support'}), 'C': doc(roots={'C1': 'challenge'})}
    repeated = audit(g, ['R1', 'R2', 'R3', 'T'])
    independent = audit(g, ['D', 'I'])
    en = [{'S1'}, {'S1'}, {'S1'}, {'S2'}, {'S2'}, set()]
    multi = [{'S1'}, {'S2'}, {'S3'}, {'C1'}, {'C2'}, {'S1'}]
    gold = {'S1', 'S2', 'S3', 'C1', 'C2'}
    added = coverage(en, multi, gold)
    null = coverage(en, list(reversed(en)), gold)
    worse = coverage(en, [{'S1'}] * 6, gold)
    checks = {
        'shared_root': repeated['root_stances'] == {'S1': ['support']},
        'four_seeds_one_root': repeated['seed_to_root_ratio'] == 4,
        'independent_control': independent['seed_to_root_ratio'] == 1,
        'counterevidence_preserved': audit(g, ['R1', 'C'])['root_stances']['C1'] == ['challenge'],
        'missing_ref_null': audit({'A': doc(['X'])}, ['A'])['seed_to_root_ratio'] is None,
        'rootless_leaf_null': audit({'A': doc()}, ['A'])['seed_to_root_ratio'] is None,
        'unverified_link_null': audit({'A': doc(roots={'X': 'support'}, unresolved=['Z'])}, ['A'])['seed_to_root_ratio'] is None,
        'cycle_null': audit({'A': doc(['B']), 'B': doc(['A'])}, ['A'])['seed_to_root_ratio'] is None,
        'self_cycle_detected': audit({'A': doc(['A'])}, ['A'])['cycle'],
        'conflict_null': audit({'A': doc(roots={'X': 'support'}), 'B': doc(roots={'X': 'challenge'})}, ['A', 'B'])['seed_to_root_ratio'] is None,
        'duplicate_seed': audit(g, ['D', 'D'])['seed_count'] == 1,
        'order_invariance': audit(g, ['T', 'R3', 'R2', 'R1']) == repeated,
        'added_recall': added['delta_percentage_points'] == 60,
        'no_gain_control': null['delta_percentage_points'] == 0,
        'negative_gain_control': worse['delta_percentage_points'] == -20,
    }
    for name, a, b, ref in [('unequal_budget', en, multi[:2], gold),
                             ('empty_gold', en, multi, set()),
                             ('outside_gold', en, multi, {'S1', 'S2'})]:
        try:
            coverage(a, b, ref)
        except ValueError:
            checks[name] = True
        else:
            checks[name] = False
    if not all(checks.values()):
        raise AssertionError(checks)
    return {'study_id': 'PT-PYI-CPLA-001', 'data_type': 'synthetic_fixture_only',
            'repeated': repeated, 'independent': independent, 'added': added,
            'null': null, 'worse': worse, 'checks': checks,
            'passed': sum(checks.values()), 'total': len(checks)}


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2, allow_nan=False))
