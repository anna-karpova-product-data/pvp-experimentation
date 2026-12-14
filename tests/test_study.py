import unittest
import numpy as np
from study import Scenario, simulate, run

class StudyTests(unittest.TestCase):
    def test_invalid(self):
        with self.assertRaises(ValueError): Scenario(clusters=5)
        with self.assertRaises(ValueError): Scenario(cross_cluster=1.1)
        with self.assertRaises(ValueError): simulate(Scenario(), 'bad', np.random.default_rng(1))
    def test_reproducible(self):
        s=Scenario(clusters=8,players_per_cluster=10)
        self.assertEqual(simulate(s,'cluster',np.random.default_rng(2)),simulate(s,'cluster',np.random.default_rng(2)))
    def test_all_designs_have_finite_intervals(self):
        s=Scenario(clusters=8,players_per_cluster=10,unequal=True,cross_cluster=.3,carryover=.04)
        for design in ('individual','cluster','switchback'):
            x=simulate(s,design,np.random.default_rng(10))
            self.assertLess(x['lo'], x['hi']); self.assertTrue(np.isfinite(x['estimate']))
    def test_null_recovery(self):
        s=Scenario(clusters=12,players_per_cluster=20,direct=0,spillover=0)
        for design in ('individual','cluster','switchback'):
            self.assertLess(abs(run(s,design,150,0)['mean_estimate']),.08)
    def test_cluster_recovers_rollout_contrast(self):
        s=Scenario(clusters=12,players_per_cluster=20,direct=.4,spillover=.2)
        self.assertAlmostEqual(run(s,'cluster',200,.6)['mean_estimate'],.6,delta=.07)
if __name__=='__main__': unittest.main()
