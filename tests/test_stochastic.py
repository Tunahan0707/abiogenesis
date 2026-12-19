import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from abiogenesis.stochastic import LangevinConfig, LangevinPhysics


class LangevinDynamicsTests(unittest.TestCase):
    def test_same_seed_reproduces_entire_trajectory(self):
        config = LangevinConfig(particle_count=8, seed=31, steps=20)
        a = LangevinPhysics.create(config)
        b = LangevinPhysics.create(config)
        for _ in range(20):
            a.advance()
            b.advance()
        self.assertEqual(a.particles, b.particles)

    def test_different_seeds_produce_different_trajectories(self):
        a = LangevinPhysics.create(LangevinConfig(particle_count=8, seed=31))
        b = LangevinPhysics.create(LangevinConfig(particle_count=8, seed=32))
        for _ in range(10):
            a.advance()
            b.advance()
        self.assertNotEqual(a.particles, b.particles)

    def test_zero_temperature_removes_velocity_through_friction(self):
        config = LangevinConfig(
            particle_count=2, box_size=100.0, electrostatic_strength=0.0,
            initial_speed=0.0, temperature=0.0, friction=2.0, dt=0.01,
        )
        sim = LangevinPhysics.create(config)
        sim.particles[0].vx = 1.0
        sim.particles[0].vy = -0.5
        sim.advance()
        self.assertLess(math.hypot(sim.particles[0].vx, sim.particles[0].vy),
                        math.hypot(1.0, -0.5))


if __name__ == "__main__":
    import math
    unittest.main()
