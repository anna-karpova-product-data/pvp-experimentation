import unittest
from pvp import Config, simulate

class SimulationTests(unittest.TestCase):
    def test_reproducibility(self):
        c = Config(players=80, clusters=4, rounds=2)
        self.assertEqual(simulate(c, 'individual'), simulate(c, 'individual'))
    def test_cluster_exposure(self):
        self.assertEqual(simulate(Config(players=80, clusters=4), 'cluster')['opponent_exposure'], [0.0, 1.0])
    def test_validation(self):
        with self.assertRaises(ValueError): Config(players=81, clusters=4)
        with self.assertRaises(ValueError): simulate(Config(), 'other')
if __name__ == '__main__': unittest.main()
