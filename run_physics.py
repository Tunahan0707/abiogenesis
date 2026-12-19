"""Run the first digital-physics experiment and write a time series."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from abiogenesis.physics import DigitalPhysics, PhysicsConfig, write_history


def main() -> None:
    config = PhysicsConfig()
    simulation = DigitalPhysics.create(config)
    history = simulation.run()
    final = history[-1]
    print("DIGITAL ABIOGENESIS — DIGITAL PHYSICS v0.2")
    print("No predefined molecules, bonds, catalysts, or replication rules.")
    print(f"Seed: {config.seed} | Particles: {config.particle_count} | Steps: {config.steps}")
    print(f"Initial total energy: {simulation.initial_total_energy:.6f}")
    print(f"Final total energy:   {final['total_energy']:.6f}")
    print(f"Largest final cluster: {final['largest_cluster']}")
    print(f"Final cluster count:   {final['cluster_count']}")
    print(f"Persistent contacts:   {final['persistent_contacts']}")
    print(f"Longest contact:       {final['max_contact_duration']} steps")
    print(f"Instant bound pairs:   {final['bound_pair_count']}")
    print(f"Largest bound cluster: {final['largest_bound_cluster']}")
    write_history(history, "physics_results.csv")
    print("Time series saved to physics_results.csv")


if __name__ == "__main__":
    main()
