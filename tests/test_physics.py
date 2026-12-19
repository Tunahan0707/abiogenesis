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

    def test_baseline_particles_share_mass_and_radius(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=12, seed=8))
        self.assertEqual({p.mass for p in sim.particles}, {1.0})
        self.assertEqual({p.radius for p in sim.particles}, {0.42})

    def test_initial_charge_is_neutral(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=12, seed=8))
        self.assertAlmostEqual(sum(p.charge for p in sim.particles), 0.0)

    def test_total_momentum_force_is_pairwise_balanced(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=8, seed=4))
        forces, _ = sim.forces_and_potential()
        self.assertAlmostEqual(sum(f[0] for f in forces), 0.0, places=9)
        self.assertAlmostEqual(sum(f[1] for f in forces), 0.0, places=9)

    def test_close_opposite_charges_can_form_an_energy_bound_pair(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=2, seed=12))
        a, b = sim.particles
        a.x, a.y, a.vx, a.vy, a.charge = 5.0, 5.0, 0.0, 0.0, 1.0
        b.x, b.y, b.vx, b.vy, b.charge = 6.0, 5.0, 0.0, 0.0, -1.0
        self.assertEqual(sim.bound_pairs(), {(0, 1)})

    def test_zero_charge_interaction_has_no_energy_bound_pairs(self):
        sim = DigitalPhysics.create(PhysicsConfig(particle_count=12, electrostatic_strength=0.0, seed=11))
        self.assertEqual(sim.bound_pairs(), set())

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
