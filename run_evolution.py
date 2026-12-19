"""Launch the evolving artificial-life sandbox."""
from __future__ import annotations

import argparse
from pathlib import Path
from src_bootstrap import add_src_to_path

add_src_to_path()

from abiogenesis.evolution import EvolutionWorld, WorldConfig
from abiogenesis.evolution_renderer import run_renderer


def main() -> None:
    parser = argparse.ArgumentParser(description="Evolving artificial-life sandbox")
    parser.add_argument("--population", type=int, default=100)
    parser.add_argument("--generations", type=int, default=1000,
                        help="target lineage depth to simulate in fast-forward mode")
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--load", type=Path)
    parser.add_argument("--headless", action="store_true",
                        help="run a fixed number of ticks without opening the renderer")
    args = parser.parse_args()
    world = EvolutionWorld.load(args.load) if args.load else EvolutionWorld(
        WorldConfig(population=args.population, seed=args.seed)
    )
    if args.headless:
        target = args.generations * 100
        while world.tick < target and world.agents:
            world.step(100)
            stats = world.statistics()
            if world.tick % 1000 == 0:
                print(stats)
        world.save("evolution_world.json")
        return
    run_renderer(world)


if __name__ == "__main__":
    main()
