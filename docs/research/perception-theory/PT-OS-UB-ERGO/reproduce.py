"""Offline replay. Build the pinned C++ library in an empty directory, never import another pyignite."""
import argparse
import csv
import hashlib
from itertools import product, combinations
import json
from collections import Counter
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

BASE = Path(__file__).resolve().parent
PIN = "6a958959e0e17b3a8019705a42e5a3aabf8771b0"
LOCK = json.loads((BASE/'core.lock.json').read_text())
CORE = BASE.parents[3] / LOCK['path']
F = np.float32
SLOPE = .01  # original PyIgnite LeakyReLU; do not alter upstream weights or kernels
AUDIT = {}
DATA = {}

def require(condition, label):
    if not condition:
        raise ValueError(label)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def compile_native(tmp):
    require(LOCK['revision'] == PIN, "wrong revision")
    for file, spec in LOCK['files'].items():
        require('..' not in Path(file).parts and not Path(file).is_absolute(), "invalid core path")
        data = (CORE/file).read_bytes()
        require(digest(data) == spec['sha256'], f"source SHA256 {file}")
        blob = hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        require(blob == spec['git_blob'], f"Git blob {file}")
        p = tmp/file
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    for kind in ("smoke", "library"):
        subprocess.run([sys.executable, str(tmp/'build.py'), '--kind', kind], check=True, cwd=tmp)
    smoke = json.loads(subprocess.check_output([tmp/'build/host/pyignite-smoke'], text=True))
    require(smoke['status']=='PASS' and smoke['checks']==7, 'native smoke')
    sys.path.insert(0, str(tmp))
    import pyignite as pi
    require(Path(pi.__file__).resolve().is_relative_to(tmp) and pi.__version__==LOCK["version"], 'native module')
    lib = Path(pi._native()._name).resolve()
    meta = json.loads(Path(str(lib)+'.build.json').read_text())
    require(lib.is_relative_to(tmp) and digest(lib.read_bytes()) == meta['binary_sha256'], 'native binary')
    build = dict(smoke=smoke, pyignite=pi.__version__, python=platform.python_version(), numpy=np.__version__,
                 machine=meta['build_host'], compiler=meta['compiler'], binary_sha256=meta['binary_sha256'],
                 source=PIN, flags=meta['command'][1:meta['command'].index('-Wextra')+2])
    return pi, build

def network(group, layers, x, oracle):
    """Use the fused output as data, compare native scalar and batched fused with discrete reference."""
    pairs = [(np.asarray(w,dtype=F),np.asarray(b,dtype=F)) for w,b in layers]
    x = np.asarray(x,dtype=F)
    ref = np.asarray(oracle,dtype=np.int64)
    fused = PI.FCBlock(pairs,backend='fused')(x)
    scalar = PI.FCBlock(pairs,backend='scalar')(x)
    split = PI.FCBlock(pairs,backend='fused',max_batch_rows=5)(x)
    require(fused.shape==ref.shape and np.array_equal(fused,scalar) and np.array_equal(fused,split),group+' native parity')
    diff = float(np.abs(fused.astype('float64')-ref).max())
    require(diff < 1e-4 and np.array_equal(np.rint(fused),ref),group+' oracle')
    stat = AUDIT.setdefault(group,dict(batches=0,rows=0,outputs=0,max_abs_error=0.0))
    stat['batches']+=1
    stat['rows']+=len(x)
    stat['outputs']+=fused.size
    stat['max_abs_error']=max(diff,stat['max_abs_error'])
    return np.rint(fused).astype('int64').tolist()

def posnet(w,b):
    # max(t,0) = (L(t)+a L(-t))/(1-a*a), where L is leaky with slope a.
    w,b=np.array(w),np.array(b)
    I=np.eye(len(b))
    return [(np.vstack([w,-w]),np.r_[b,-b]),(np.hstack([I,SLOPE*I])/(1-SLOPE**2),np.zeros(len(b)))]

def write_rows(name, rows):
    require(len(rows)>0,name)
    with (OUT/(name+'.csv')).open('w',encoding='utf-8',newline='') as file:
        f=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        f.writeheader()
        f.writerows(rows)

def adaptive(table):
    from functools import lru_cache
    ways=list(table.values())
    rules=list(table)
    def split(ids,j):
        parts={}
        for i in ids:
            parts.setdefault(ways[i][j],[]).append(i)
        return [tuple(g) for g in parts.values()]
    @lru_cache(None)
    def cost(ids):
        if len(ids)==1: return 0,0
        # Only strict partitions can help. On ties use the smallest height.
        options=[]
        for j in range(1,13):
            parts=split(ids,j)
            if len(parts)>1:
                options.append((1+max(cost(g)[0] for g in parts),j))
        return min(options)
    # Independent feasibility predicate by bounded search, with different ordering.
    @lru_cache(None)
    def possible(candidates,left):
        if len(candidates)<2:return True
        if not left:return False
        for j in reversed(range(1,13)):
            values={ways[i][j] for i in candidates}
            if len(values)<2:continue
            if all(possible(frozenset(i for i in candidates if ways[i][j]==v),left-1) for v in values):
                return True
        return False
    paths=[]
    report={}
    for cap in (6,7,8):
        initial=tuple(range(2**cap-1))
        best,first=cost(initial)
        require(possible(frozenset(initial),best) and not possible(frozenset(initial),best-1),'adaptive minimality')
        lengths=Counter()
        for t in initial:
            ids=initial
            path=[]
            while len(ids)>1:
                _,j=cost(ids)
                ans=ways[t][j]
                ids=tuple(i for i in ids if ways[i][j]==ans)
                path.append([j,ans,len(ids)])
            require(ids==(t,) and len(path)<=best,'unresolved stair path')
            lengths[len(path)]+=1
            paths.append(dict(cap=cap,steps=rules[t],length=len(path),trace=json.dumps(path,separators=(',',':'))))
        require(max(lengths)==best,'worst path')
        report[str(cap)]=dict(worst=best,first=first,lengths=dict(sorted(lengths.items())))
    write_rows('os_adaptive',paths)
    return report

def stairs():
    # Each height is a layer. State j holds paths from a specified starting height to j.
    # All origins in parallel. Identity carries the previous counts to the next layer.
    counts=[]
    for mask in range(1,256):
        steps=[k for k in range(1,9) if mask & (1<<(k-1))]
        layers=[]
        for j in range(1,13):
            W=np.eye(13)
            for s in steps:
                if j>=s: W[j,j-s]=1
            layers.append((W,np.zeros(13)))
        # Independent explicit walk enumeration (no recurrence over counts).
        ways=[0]*13
        todo=[0]
        while todo:
            at=todo.pop()
            ways[at]+=1
            todo.extend(at+d for d in steps if at+d<=12)
        ref=[[ways[j-i] if j>=i else 0 for j in range(13)] for i in range(13)]
        res=network('OS.stairs',layers,np.eye(13),ref)
        counts.append(dict(steps='-'.join(map(str,steps)),**{f'n{j}':v for j,v in enumerate(res[0])}))
    write_rows('os_paths',counts)
    table={d['steps']:[d['n'+str(i)] for i in range(13)] for d in counts}
    require(table['1-2'][6:8]==[13,21] and table['1-3'][7]==9,'parent tasks')
    require(table['1-4'][7:9]==[5,7] and table['2-3-4'][7:9]==[5,8],'new counterexample')
    panels=[]
    cases={}
    for cap in (6,7,8):
        seqs = list(table.values())[:2**cap-1]
        best=99
        minimal=[]
        full=0
        for size in range(1,13):
            for tests in combinations(range(1,13),size):
                freq=Counter(tuple(row[j] for j in tests) for row in seqs)
                unique=len(freq)==len(seqs)
                if unique:
                    full+=1
                    if size<best: best=size
                    if size==best: minimal.append(list(tests))
                panels.append(dict(cap=cap,n=size,questions='-'.join(map(str,tests)),
                                   signatures=len(freq),worst=max(freq.values()),
                                   unresolved_pairs=sum(v*(v-1)//2 for v in freq.values()),all_distinct=int(unique)))
        cases[str(cap)]=dict(rules=len(seqs),minimum=best,panels=minimal,qualifying=full,
                            four_question_signatures=len({tuple(r[i] for i in (2,6,9,10)) for r in seqs}))
    require(len(panels)==3*4095,'exhaustion')
    require([(i['minimum'],len(i['panels'])) for i in cases.values()]==[(4,7),(5,5),(6,1)], 'identified sets')
    write_rows('os_panels',panels)
    for c,r in adaptive(table).items():cases[c]["adaptive"]=r
    return cases

def documents():
    cards={k:(BASE/'inputs'/(k+'.md')).read_text(encoding='utf8') for k in ('17','42','26','58')}
    require(all(len(cards[k].split('\n\n')[1])==60 for k in ('17','42')),'first round cards')
    parts=lambda k:[s.strip() for s in cards[k].split('---')[1:]]
    require(len(parts('26'))==2 and parts('26')==parts('58')[::-1],'card order')
    # Evidence can rule out either world. Conflict is explicitly different from missing.
    # Column 0 only says "first printing". It is irrelevant to the authoritative record.
    x=list(product((0,1),repeat=3))
    ref=[]
    for first,cert7,cert8 in x:
        worlds=[t for t in (7,8) if not(cert7 and t!=7) and not(cert8 and t!=8)]
        ref.append([int(worlds==[7]),int(worlds==[8]),int(len(worlds)==2),int(not worlds)])
    model=posnet([[0,1,-1],[0,-1,1],[0,-1,-1],[0,1,1]],[0,0,1,-1])
    y=network('OS.evidence',model,x,ref)
    kinds=['seven','eight','unknown','conflict']
    z=[dict(first=a,cert7=b,cert8=c,status=kinds[p.index(1)]) for (a,b,c),p in zip(x,y)]
    require(y[:4]==y[4:],'edition leakage')
    write_rows('os_evidence',z)
    paths=[]
    for prior,order in product(('17','42'),('26','58')):
        evidence=[]
        for text in parts(order):
            if '原定時間以呢一版為準' in text: evidence.append((1,0,1))
            elif '重印時可能改過時間' in text: evidence.append((0,0,0))
            else: raise ValueError('unmapped vignette')
        labels=[z[x.index(v)]['status'] for v in evidence]
        require(labels==(['eight','unknown'] if order=='26' else ['unknown','eight']), 'route key')
        paths.append(dict(primer=prior,edition_order=order,first=labels[0],second=labels[1]))
    write_rows('os_routes',paths)
    return dict(routes=len(paths),combinations=len(z),edition_flips=sum(left!=right for left,right in zip(y[:4],y[4:])))

def hidden_bounds():
    with (BASE/'inputs/example.csv').open(encoding='utf-8') as fp: demo=list(csv.DictReader(fp))
    require(len(demo)==len({s['example'] for s in demo})==12 and all(s[a] in ('C','W','U') for s in demo for a in 'AB'),'UB input')
    tally={a:Counter(s[a] for s in demo) for a in 'AB'}
    a,b=tally['A']['U'],tally['B']['U']
    d=tally['B']['C']-tally['A']['C']
    require((a,b,d)==(2,6,-1),'frozen example')
    # Evaluate all 8-bit completions through FCBlock. Each input bit is one unresolved selection.
    codes=list(product((0,1),repeat=a+b))
    vals=[]
    for s in codes:
        it=iter(s)
        ca,cb=[sum(next(it) if r[q]=='U' else int(r[q]=='C') for r in demo) for q in 'AB']
        vals.append([s.count(1),ca,cb,cb-ca])
    wh=np.asarray([[1]*(a+b),[1]*a+[0]*b,[0]*a+[1]*b,[-1]*a+[1]*b])
    layers=[(np.eye(a+b),np.zeros(a+b)),(wh,[0,tally['A']['C'],tally['B']['C'],d])]
    y=network('UB.completions',layers,codes,vals)
    write_rows('ub_worlds',[dict(completion='u'+''.join(map(str,x)),k=k,A=ca,B=cb,B_minus_A=z) for x,(k,ca,cb,z) in zip(codes,y)])
    # L=d-a+|k-a|, H=d+b-|k-b|. Reference groups by k without relying on formula.
    # Also exercise reversed A/B and every combination of 0..8 missed selections.
    tests,ref=[],[]
    for aa in range(9):
        for bb in range(9):
            for dd in (-1,0,1):
                for k in range(aa+bb+1):
                    ds=[dd+j-i for i in range(aa+1) for j in range(bb+1) if i+j==k]
                    tests.append([aa,bb,dd,k])
                    ref.append([min(ds),max(ds)])
    # Last two pre-activations remain positive on this grid; projection removes the +16 offset.
    W=[[ -1,0,0,1],[1,0,0,-1],[0,-1,0,1],[0,1,0,-1],[-1,0,1,0],[0,1,1,0]]
    q=1/(1-SLOPE)
    model=[(W,[0,0,0,0,16,16]),([[q,q,0,0,1,0],[0,0,-q,-q,0,1]],[-16,-16])]
    lookup=dict(zip(map(tuple,tests),network('UB.bounds',model,tests,ref)))
    hist=[]
    for k in range(a+b+1):
        lo,hi=lookup[(a,b,d,k)]
        rev=lookup[(b,a,-d,k)]
        freq=Counter(z for j,ca,cb,z in y if j==k)
        require([min(freq),max(freq)]==[lo,hi] and rev==[-hi,-lo],'symmetry')
        require(sorted(freq)==list(range(lo,hi+1,2)),'discrete support')
        hist.append(dict(k=k,low=lo,high=hi,counts=dict(sorted(freq.items())),completions=sum(freq.values())))
    write_rows('ub_bounds',[{**r,'counts':json.dumps(r['counts'],sort_keys=True)} for r in hist])
    require(hist[4]['counts']=={-1:15,1:40,3:15},'no k4 tie')
    return dict(tally=tally,bounds=hist,grid=len(tests),common_both=sum(s['A']!='U' and s['B']!='U' for s in demo))

def stop():
    states=list(product((0,1),repeat=6))
    ref=[[int(active and yes and channel and not stop and not fault)] for active,yes,channel,stop,fault,auto in states]
    ys=network('UB.stop',posnet([[1,1,1,-1,-1,0]],[-2]),states,ref)
    fields=['active','current_yes','backup_ready','stop','fault','auto_yes','continue']
    write_rows('ub_stop',[dict(zip(fields,list(x)+y)) for x,y in zip(states,ys)])
    table={state:y[0] for state,y in zip(states,ys)}
    require(all(table[s]==table[s[:-1]+(1-s[-1],)] for s in states),'automatic default has authority')
    tails=list(product((0,1),repeat=5))
    no_restart=sum(table[(0,)+t] for t in tails)
    require(no_restart==0 and sum(table.values())==2, 'restart/stop condition')
    transitions=0
    for state in states:
        after=table[state]
        for t in tails:
            nxt=table[(after,)+t]
            require(not nxt or (after and not state[3] and not state[4]),'stop unlocked')
            transitions+=1
    return dict(states=len(states),continued=sum(table.values()),restart=no_restart,transitions=transitions)

def policy(rows):
    # Five deliberately simple decision rules, not measurements of people.
    # Input is only the complete cards. A masked field is never recoded as false.
    complete=[r for r in rows if r['hours_shown'] and r['source_shown']]
    x=[[int(r['hours']==8),int(r['source']=='salary'),int(r['source']=='rent'),r['balance_k']] for r in complete]
    ref=[[int(r['care']=='yes'),int(r['wage']=='yes'),int(r['own_income']=='yes'),int(r['balance_k']>=0),1] for r in complete]
    # Integer balance in thousands. R(b+1)-R(b) = 1 if b>=0, else 0.
    W=[[1,0,0,0],[0,1,0,0],[0,1,1,0],[0,0,0,1],[0,0,0,1]]
    hid,(proj,bias)=posnet(W,[0,0,0,1,0])
    proj[3]-=proj[4]
    proj[4]=0
    bias[4]=1
    y=network('ERGO.rules',[hid,(proj,bias)],x,ref)
    names=['care_only','salary_only','salary_or_rent','no_deficit','unconditional']
    rubric={tuple([r['hours'],r['source'],r['expense_k']]):v for r,v in zip(complete,y)}
    chain=[(8,'salary',18),(8,'rent',18),(8,'support',18),(0,'support',18),(0,'support',27)]
    key={card:letter for card,letter in zip(chain,'ABCDE')}
    rows=[dict(card=key.get((h,s,e),''),hours=h,source=s,expense_k=e,**dict(zip(names,v))) for (h,s,e),v in rubric.items()]
    write_rows('ergo_rules',rows)
    by_size=Counter()
    for n in range(1,13):
        for subset in combinations(y,n):
            if len(set(zip(*subset)))==5:by_size[n]+=1
    signatures={n:''.join(str(rubric[t][j]) for t in chain) for j,n in enumerate(names)}
    require(len(set(signatures.values()))==5 and min(by_size)==3 and by_size[3]==40,'rule separation')
    for left,right in zip(chain,chain[1:]):
        require(sum(a!=b for a,b in zip(left,right))==1,'chain fields')
        require(sum(a!=b for a,b in zip(rubric[left],rubric[right]))==1,'chain outputs')
    return dict(minimum=min(by_size),triples=by_size[3],chain=signatures)

def ergo():
    # Yesterday's care hours are distinct from the source of this month's money.
    # A wage may include paid leave; a job title and occupation are never supplied.
    sources=['salary','rent','support']
    worlds=list(product((0,8),sources))
    observations=list(product((0,8),sources,(0,1),(0,1),(18,27)))
    x=[]; ref=[]
    for h,s,show_h,show_s,expense in observations:
        x.append([int(show_h and h==v) for v in (0,8)]+[int(show_s and s==v) for v in sources]+[24,expense])
        feasible=[int((not show_h or hx==h) and (not show_s or sx==s)) for hx,sx in worlds]
        ref.append(feasible+[24-expense])
    W=[[-int(h!=v) for v in (0,8)]+[-int(s!=v) for v in sources]+[0,0] for h,s in worlds]
    hidden,projection=posnet(W,[1]*6)
    first=np.vstack((hidden[0],np.eye(7)[-2:]))
    second=np.zeros((7,14))
    second[:6,:12]=projection[0]
    second[6,-2:]=[1,-1]
    layers=[(first,np.r_[hidden[1],0,0]),(second,[0]*7)]
    vals=network('ERGO.worlds',layers,x,ref)
    rows=[]
    for (h,s,sh,ss,expense),pred in zip(observations,vals):
        allowed=[w for w,v in zip(worlds,pred[:6]) if v]
        def identify(test):
            outputs={test(*w) for w in allowed}
            return 'unknown' if len(outputs)>1 else ('yes' if outputs.pop() else 'no')
        rows.append(dict(hours=h,source=s,hours_shown=sh,source_shown=ss,expense_k=expense,
                         balance_k=pred[-1],compatible=len(allowed),care=identify(lambda h,s:h==8),
                         wage=identify(lambda h,s:s=='salary'),own_income=identify(lambda h,s:s!='support'),
                         compatible_ids='|'.join(str(i+1) for i,b in enumerate(pred[:6]) if b)))
    write_rows('ergo_worlds',rows)
    by={(r['hours'],r['source'],r['hours_shown'],r['source_shown'],r['expense_k']):r for r in rows}
    for h,s,sh,ss,exp in observations:
        r=by[h,s,sh,ss,exp]
        if not ss:require(all(r['compatible_ids']==by[h,s2,sh,ss,exp]['compatible_ids'] for s2 in sources),'source leak')
        if not sh:require(r['compatible_ids']==by[8-h,s,sh,ss,exp]['compatible_ids'],'hours leak')
        require(r['compatible_ids']==by[h,s,sh,ss,45-exp]['compatible_ids'],'expense leak')
        require(r['balance_k']==24-exp,'balance')
    contrasts=[]
    for expense in (18,27):
        for left,right in combinations(worlds,2):
            p=by[*left,1,1,expense]
            q=by[*right,1,1,expense]
            if (left[0]!=right[0])+(left[1]!=right[1]) !=1:continue
            contrasts.append(dict(expense_k=expense,left=str(left),right=str(right),
                care_flip=int(p['care']!=q['care']),wage_flip=int(p['wage']!=q['wage']),
                own_flip=int(p['own_income']!=q['own_income']),budget_flip=int(p['balance_k']!=q['balance_k'])))
    require(len(contrasts)==18 and all(t['budget_flip']==0 for t in contrasts),'budget invariant')
    write_rows('ergo_pairs',contrasts)
    return dict(policies=policy(rows),scenarios=len(rows),distinct_inputs=len(set(map(tuple,x))),pairs=len(contrasts),mask_sizes=[by[8,'rent',h,s,18]['compatible'] for h,s in product((0,1),repeat=2)],
                changed={k:sum(r[k+'_flip'] for r in contrasts) for k in ['care','wage','own','budget']})

def main():
    global OUT,PI
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',default=str(BASE/'replay'))
    args=ap.parse_args()
    OUT=Path(args.output).resolve()
    require(not OUT.is_relative_to(CORE.resolve()) and
            not OUT.is_relative_to((BASE/'results').resolve()) and
            not OUT.is_relative_to((BASE/'inputs').resolve()) and
            OUT != BASE, 'choose different output')
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'validation.json').unlink(missing_ok=True)
    with TemporaryDirectory() as scratch:
        PI,build=compile_native(Path(scratch).resolve())
        for key,d in json.loads((BASE/'inputs.lock.json').read_text()).items():
            require(digest((BASE/'inputs'/key).read_bytes())==d,key)
        DATA.update(stairs=stairs(),documents=documents(),unbound=hidden_bounds(),stop=stop(),ergo=ergo())
        out=lambda p,o:p.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        out(OUT/'summary.json',DATA)
        out(OUT/'build.json',build)
        audit=dict(status='PASS',native_variants=['fused','scalar','fused batch=5'],same_fp32=True,
                   integer_oracle_tolerance=1e-4,outputs=sum(v['outputs'] for v in AUDIT.values()),groups=AUDIT)
        names=['os_paths','os_adaptive','os_panels','os_evidence','os_routes','ub_worlds','ub_bounds','ub_stop','ergo_worlds','ergo_pairs','ergo_rules']
        frozen=json.loads((BASE/'results'/'reference.json').read_text())
        require(set(frozen)=={n+'.csv' for n in names}|{'summary.json'},'incomplete reference results')
        for name,sha in frozen.items():
            b=(OUT/name).read_bytes()
            require(digest(b)==sha,f'replay mismatch {name}')
            tracked=BASE/'results'/name
            if tracked.exists():
                require(tracked.read_bytes()==b,f'published copy mismatch {name}')
        out(OUT/'validation.json',audit)
        print(json.dumps(audit,indent=2))
        print("Verified against",len(frozen),"frozen result digests.")
if __name__=='__main__':
    main()
