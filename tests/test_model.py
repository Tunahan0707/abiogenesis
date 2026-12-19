import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from abiogenesis.model import Config, Simulation


class SimulationTests(unittest.TestCase):
    def test_initial_population_contains_only_monomers(self):
        sim = Simulation.create(Config(initial_monomers=40))
        self.assertEqual(sim.molecule_count, 40)
        self.assertTrue(all(len(molecule) == 1 for molecule in sim.population))

    def test_ligation_conserves_bits(self):
        sim = Simulation.create(Config(initial_monomers=10))
        before = sim.total_bits
        sim.config = Config(
            initial_monomers=10,
            spontaneous_ligation_probability=1.0,
            max_reaction_probability=1.0,
            catalytic_bonus=0.0,
            reaction_trials_per_step=1,
        )
        sim.energy = 100.0
        self.assertTrue(sim._attempt_ligation())
        self.assertEqual(sim.total_bits, before)

    def test_no_predefined_replicator_at_initialization(self):
        sim = Simulation.create(Config(seed=123, initial_monomers=100))
        self.assertTrue(all(len(molecule) == 1 for molecule in sim.population))

    def test_same_seed_is_reproducible(self):
        config = Config(steps=30, seed=9)
        self.assertEqual(
            Simulation.create(config).run(),
            Simulation.create(config).run(),
        )

    def test_population_never_exceeds_capacity(self):
        config = Config(steps=100, max_population=60, initial_monomers=60)
        sim = Simulation.create(config)
        sim.run()
        self.assertLessEqual(sim.molecule_count, config.max_population)


if __name__ == "__main__":
    unittest.main()
