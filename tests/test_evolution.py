import tempfile
import unittest
from pathlib import Path

from src_bootstrap import add_src_to_path
add_src_to_path()

from abiogenesis.evolution import EvolutionWorld, WorldConfig


class EvolutionTests(unittest.TestCase):
    def make_world(self):
        return EvolutionWorld(WorldConfig(population=8, food_patches=5, seed=4))

    def test_seed_reproduces_initial_state(self):
        a, b = self.make_world(), self.make_world()
        self.assertEqual([(x.x, x.y, x.genome) for x in a.agents],
                         [(x.x, x.y, x.genome) for x in b.agents])

    def test_interventions_are_logged(self):
        world = self.make_world()
        agent = world.agents[0]
        self.assertTrue(world.bless(agent.id, 1.0))
        self.assertTrue(world.mutate_agent(agent.id))
        world.add_food(4, 5)
        self.assertEqual(3, len(world.interventions))

    def test_step_advances_and_population_stays_bounded(self):
        world = self.make_world()
        world.step(300)
        self.assertEqual(300, world.tick)
        self.assertLessEqual(len(world.agents), world.config.max_population)

    def test_save_load_preserves_world(self):
        world = self.make_world()
        world.step(10)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "world.json"
            world.save(path)
            restored = EvolutionWorld.load(path)
        self.assertEqual(world.tick, restored.tick)
        self.assertEqual(len(world.agents), len(restored.agents))
        self.assertEqual(world.agents[0].genome, restored.agents[0].genome)


if __name__ == "__main__":
    unittest.main()
