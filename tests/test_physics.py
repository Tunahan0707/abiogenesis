import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from abiogenesis.physics import DigitalPhysics, PhysicsConfig


class DigitalPhysicsTests(unittest.TestCase):
    def test_seed_reproduces_initial_state(self):
        a = DigitalPhysics.create(PhysicsConfig(particle_count=8, seed=3))
        b = DigitalPhysics.create(PhysicsConfig(particle_count=8, seed=3))
        self.assertEqual(a.particles, b.particles)

    def test_initial_charge_is_neutral(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=12, seed=8))
        self.assertAlmostEqual(sum(p.charge for p in sim.particles), 0.0)

    def test_total_force_is_pairwise_balanced(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=8, seed=4))
        forces, _ = sim.forces_and_potential()
        self.assertAlmostEqual(sum(f[0] for f in forces), 0.0, places=9)
        self.assertAlmostEqual(sum(f[1] for f in forces), 0.0, places=9)

    def test_cluster_measurement_partitions_all_particles(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=12, seed=5))
        groups = sim.clusters()
        flattened = [i for group in groups for i in group]
        self.assertEqual(sorted(flattened), list(range(12)))

    def test_integration_keeps_particles_inside_periodic_box(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=10, steps=5, seed=6))
        for _ in range(5):
            sim.advance()
        for p in sim.particles:
            self.assertGreaterEqual(p.x, 0.0)
            self.assertLess(p.x, sim.config.box_size)
            self.assertGreaterEqual(p.y, 0.0)
            self.assertLess(p.y, sim.config.box_size)

    def test_energy_drift_is_small_for_short_run(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=10, steps=100, dt=0.0005, seed=7))
        initial = sim.total_energy()
        for _ in range(100):
            sim.advance()
        relative_drift = abs(sim.total_energy() - initial) / max(1.0, abs(initial))
        self.assertLess(relative_drift, 0.02)


if __name__ == "__main__":
    unittest.main()
