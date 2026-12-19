"""Run the default digital abiogenesis experiment."""
from collections import Counter
from pathlib import Path
import sys

# Support running directly from a fresh clone without installing the package.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from abiogenesis.model import Config, Simulation, write_csv


def main() -> None:
    config = Config()
    simulation = Simulation.create(config)
    history = simulation.run()

    print("DIGITAL ABIOGENESIS — ARTIFICIAL CHEMISTRY v0.1")
    print("No predefined replicator or copying rule.")
    print(f"Seed: {config.seed} | Steps: {config.steps}")
    print("-" * 78)
    for row in history:
        if row["step"] == 1 or row["step"] % 500 == 0:
            print(
                f"Step {row['step']:4d} | molecules {row['population']:3d} | "
                f"unique {row['unique_sequences']:3d} | "
                f"polymers {row['polymer_count']:3d} | "
                f"catalysed this step {row['step_catalysed']:2d} | "
                f"energy {row['energy']:6.1f}"
            )

    print("-" * 78)
    print(f"Final molecules: {simulation.molecule_count}")
    print(f"Unique sequences: {len(simulation.population)}")
    print(f"Total ligations: {simulation.total_ligations}")
    print(f"Catalysed ligations: {simulation.catalysed_ligations}")
    if simulation.first_catalysed_step is None:
        print("No catalysed ligation occurred in this run.")
    else:
        print(f"First catalysed ligation: step {simulation.first_catalysed_step}")

    print("\\nMost common molecules:")
    for molecule, count in Counter(simulation.population).most_common(12):
        print(f"  {molecule:<12} x{count}")

    write_csv(history, "results.csv")
    print("\\nTime series saved to results.csv")


if __name__ == "__main__":
    main()
