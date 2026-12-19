# Digital Abiogenesis / Artificial Universe

An exploratory Python project studying whether simple, general interaction rules can
produce persistent organization and eventually life-like behaviour. It is not a
scientifically validated model of the origin of terrestrial life.

## Start here: run the experiment and watch it

**Windows:** double-click `run_explorer.bat`.

**Linux/macOS:** run `bash run_explorer.sh` from this folder.

The launcher creates a local virtual environment, installs the small renderer
dependency, runs a reproducible parameter survey, ranks candidate trajectories
with a transparent heuristic, and opens the interactive viewer.

Controls: Space pause/play; Left/Right step; Up/Down playback speed; 1–3 switch
between shortlisted runs; T trails; C contact lines; R restart; Esc quit.

To reopen saved results without rerunning the survey:

```bash
python run_explorer.py --skip-experiments
```

The expanded survey tests 48 particles across 72 combinations: three interaction
strengths, three temperatures, two friction values, and four random seeds. The
box grows with the square root of particle count to keep the initial number
density comparable to the earlier 24-particle experiment. Each run lasts 2,400
steps; the viewer presents the three highest-scoring trajectories.
The score is only a viewing heuristic based on nontrivial clustering, persistent
contacts, and instantaneous bound-pair proxies. It is not a definition of life,
fitness, or replication. Inspect the raw behaviour rather than treating the
ranking as a scientific conclusion.

## Model

Particles move in a 2-D periodic square. They share mass and radius and carry
one of two signed charge values. Interactions consist of a short-range repulsive
core and an artificial screened charge-like interaction. There are no encoded
molecules, bonds, catalysts, templates, or replication rules.

The stochastic engine adds a Langevin heat bath: friction plus Gaussian thermal
kicks linked by the fluctuation-dissipation relation. It uses seeded
pseudorandomness, so an identical seed reproduces a trajectory. This is a
stochastic mathematical model, not hardware true randomness or quantum mechanics.

This is an intentionally artificial, dimensionless world—not real
electromagnetism, chemistry, or a model of terrestrial abiogenesis.

## Development

Python 3.10+.

```bash
python -m unittest discover -s tests -v
```

The deterministic v0.2 engine remains available through `python run_physics.py`.
The original binary-string v0.1 baseline remains available through
`python run_simulation.py`.
