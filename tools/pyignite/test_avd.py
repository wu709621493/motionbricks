import unittest
from avd_benchmark import run, business_score, CUES, PROFILES, WEIGHTS

class TestAVD(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r=run(); cls.m=cls.r['modes']
    def test_row_count(self): self.assertEqual(self.r['row_count'],128)
    def test_unique_design(self): self.assertEqual(len({(r['profile'],tuple(r['cues'].values())) for r in self.r['rows']}),128)
    def test_cue_balance(self):
        for p in PROFILES:
            for k in CUES: self.assertEqual(sum(r['cues'][k] for r in self.r['rows'] if r['profile']==p),16)
    def test_decoupled_gaps(self): self.assertTrue(all(x==0 for x in self.m['decoupled']['cue_marginal_gaps'].values()))
    def test_decoupled_spans(self): self.assertTrue(all(x==0 for x in self.m['decoupled']['within_profile_spans'].values()))
    def test_confounded_gaps(self): self.assertEqual(self.m['confounded']['cue_marginal_gaps'],WEIGHTS)
    def test_confounded_spans(self): self.assertTrue(all(x==20 for x in self.m['confounded']['within_profile_spans'].values()))
    def test_profile_means(self):
        for m in self.m.values(): self.assertEqual(m['profile_means'],PROFILES)
    def test_rank(self):
        self.assertEqual(self.m['decoupled']['strict_rank_reversals'],0)
        self.assertGreater(self.m['confounded']['strict_rank_reversals'],0)
    def test_pairs(self): self.assertTrue(all(m['ordered_cross_profile_pairs']==6144 for m in self.m.values()))
    def test_invalid_cues(self):
        with self.assertRaises(ValueError): business_score('A',{})
    def test_invalid_mode(self):
        with self.assertRaises(ValueError): business_score('A',dict.fromkeys(CUES,0),'wrong')

if __name__=='__main__': unittest.main(verbosity=2)
