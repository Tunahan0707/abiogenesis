"""Run a seeded stochastic digital-physics experiment."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from abiogenesis.stochastic import LangevinConfig, LangevinPhysics
from abiogenesis.physics import write_history


def main() -> None:
    config = LangevinConfig()
    simulation = LangevinPhysics.create(config)
    history = simulation.run()
    final = history[-1]
    print("STOCHASTIC DIGITAL PHYSICS v0.3")
    print("Langevin bath: friction + random thermal kicks; no encoded bonds or replication.")
    print(f"Seed: {config.seed} | Particles: {config.particle_count} | Steps: {config.steps}")
    print(f"Bath temperature: {config.temperature} | Friction: {config.friction}")
    print(f"Final kinetic energy: {final['kinetic_energy']:.6f}")
    print(f"Final largest cluster: {final['largest_cluster']}")
    print(f"Persistent contacts: {final['persistent_contacts']}")
    print(f"Instant bound pairs: {final['bound_pair_count']}")
    write_history(history, "stochastic_results.csv")
    print("Time series saved to stochastic_results.csv")


if __name__ == "__main__":
    main()
