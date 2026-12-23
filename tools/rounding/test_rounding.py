from pathlib import Path
import unittest
from decimal import Decimal as D
from itertools import product
import csv
import operator
from rounding import audit,prepare,MODES

ops={'<':operator.lt,'<=':operator.le,'>':operator.gt,'>=':operator.ge}
with open(Path(__file__).with_name('example.csv')) as f:
    examples=list(csv.DictReader(f))


class Test(unittest.TestCase):
    def test_examples(self):
        a,b,c,d,e,f,g,h,i,j=audit(examples)
        self.assertTrue(a['rounding_explains_conflict'])
        self.assertEqual(b['interval'],'[3.445,4.445)')
        self.assertEqual(b['direct'],'3')
        self.assertEqual(b['chain'],['3.45','3.5','4'])
        self.assertEqual(c['status'],'UNRESOLVED')
        self.assertFalse(d['flip'])
        self.assertEqual(d['status'],'CONTRADICTED')
        self.assertEqual(e['direction'],'loss')
        self.assertEqual(e['status'],'SUPPORTED')
        self.assertEqual(f['status'],'UNRESOLVED')
        self.assertEqual(g['status'],'SUPPORTED')
        self.assertFalse(h['path_matches'])
        self.assertFalse(h['rounding_explains_conflict'])
        self.assertEqual(i['status'],'INCOMPATIBLE_IF_ROUNDED')
        self.assertEqual(j['status'],'CONSISTENT_IF_ROUNDED')

    def test_grid(self):
        rows=[]
        for n,mode,op,steps in product(range(-550,551),MODES,ops,['','1>0']):
            x=D(n)/100
            y=x.quantize(D('.1'),MODES[mode]) if steps else x
            y=y.quantize(D(1),MODES[mode])
            rows.append(dict(examples[0],id=str(len(rows)),raw=str(x),shown=str(y),
                             op=op,mode=mode,steps=steps,cutoff=str(int(y))))
        result=audit(rows)
        for r in result:
            test=ops[r['op']]
            x,y,t=map(D,[r['raw'],r['shown'],r['cutoff']])
            self.assertEqual(r['flip'],test(x,t)!=test(y,t))
            self.assertEqual(r['raw_pass'],test(x,t))
            self.assertTrue(r['path_matches'])
        for engine in ['scalar','numpy']:
            self.assertEqual(result,audit(rows,engine))

    def test_reverse(self):
        # Independent forward enumeration including ties on both sides of zero.
        for mode,steps in product(MODES,['','1>0','2>1>0']):
            buckets={}
            for i in range(-3500,3501):
                x=y=D(i)/1000
                for n in (steps or '0').split('>'):
                    y=y.quantize(D(1).scaleb(-int(n)),MODES[mode])
                buckets.setdefault(y,[]).append(x)
            for y in range(-2,3):
                a=dict(examples[2],shown=str(y),mode=mode,steps=steps)
                span=prepare(a)[0]['interval']
                lo,hi=map(D,span[1:-1].split(','))
                self.assertEqual(lo+(span[0]=='(')*D('.001'),min(buckets[y]))
                self.assertEqual(hi-(span[-1]==')')*D('.001'),max(buckets[y]))
                for t,op in product([lo,hi,D(y)],ops):
                    r=audit([dict(a,cutoff=str(t),op=op)])[0]
                    self.assertEqual(r['sensitive'],len({ops[op](x,t) for x in buckets[y]})==2)
                    if not r['sensitive']:
                        self.assertEqual(r['status']=='CONSISTENT_IF_ROUNDED',ops[op](D(y),t))

    def test_edge(self):
        r=audit([dict(examples[0],raw='3.'+'9'*40)])[0]
        self.assertTrue(r['flip'])
        for d,op in [('0.00','<'),('1.00','>')]:
            r=audit([dict(examples[5],shown=d,cutoff=d,op=op)])[0]
            self.assertFalse(r['sensitive'])
        self.assertEqual(audit([dict(examples[0],claim='')])[0]['status'],'NO_CLAIM')

    def test_invalid(self):
        for bad in [dict(raw='NaN'),dict(kind='p'),dict(steps='0>1'),dict(mode='guess')]:
            with self.assertRaises(ValueError): audit([dict(examples[0],**bad)])
        with self.assertRaises(ValueError): audit(examples*2)

    def test_summary(self):
        from summary import summarize
        with open(Path(__file__).with_name('proteins.csv')) as f:
            s=summarize(audit(list(csv.DictReader(f))))
        self.assertEqual((s['gain'],s['loss'],s['net_percentage_points']),(3,0,60))
        self.assertIsNone(summarize(audit([examples[2],examples[7]]))['net_percentage_points'])
        with self.assertRaises(ValueError): summarize(audit(examples))
