# Digital Abiogenesis / Artificial Universe

An exploratory Python project studying whether simple, general interaction rules can
produce persistent organization and eventually life-like behaviour. It is not a
scientifically validated model of the origin of terrestrial life.

## Current direction: v0.2 digital physics

The project is moving from a hand-authored artificial-chemistry model to a minimal
particle world. Particles have mass, radius, signed charge, position, and velocity.
The baseline keeps mass and radius identical across particles to isolate charge
effects. They interact through a short-range repulsive core and a screened charge-like
force. There are no predefined molecules, bonds, catalysts, templates, or replication
rules. Clusters and contact lifetimes are measured afterward; measurements do not
affect the simulation.

This is an intentionally artificial, dimensionless 2-D world—not real electromagnetism
or chemistry. See [the architecture and research plan](docs/architecture.md).

## Run the new particle experiment

Python 3.10+; no third-party dependencies.

```bash
python run_physics.py
```

Writes `physics_results.csv`.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Stochastic particle experiment (v0.3)

The stochastic engine reuses the v0.2 particle interactions and adds one
mechanism: a Langevin heat bath (friction plus Gaussian thermal kicks).
It runs on an ordinary computer and uses a seeded pseudorandom generator;
the same seed reproduces a trajectory. This is stochastic modelling, not
quantum mechanics or hardware true randomness.

```bash
python run_stochastic.py
```

See [stochastic dynamics and experiments](docs/stochastic-dynamics.md).
The deterministic v0.2 engine remains available as a control.

## Previous baseline

The original binary-string ligation experiment remains in `src/abiogenesis/model.py`
and can still be run with `python run_simulation.py`. Treat it as a separate v0.1
baseline; its hand-authored catalytic rule is not part of the new particle world.
