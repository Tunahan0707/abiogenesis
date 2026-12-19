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


## Evolving artificial life (experimental branch)

This branch adds a separate continuous-generation ecosystem with inheritable
small neural controllers. Agents sense nearby food, nearby agents, the previous
signal emitted by a neighbour, their own energy, and a noise input. Their
controller produces turning, movement, a scalar signal, and a reproduction
tendency. Survival and reproduction depend on energy; no behaviour is assigned
a fitness score. Children inherit controller genomes with random mutations.

### Run on Windows

```powershell
python -m pip install -r requirements-renderer.txt
python run_evolution.py
```

Or double-click `run_evolution.bat`.

### God-mode controls

- Click an agent to inspect its lineage, energy, age and offspring.
- Click empty ground to add food; right-click to add a larger food patch.
- `SPACE`: pause/resume; Up/Down: simulation speed.
- `G`: introduce a new agent; `E`: give selected agent energy.
- `M`: mutate selected genome.
- `1` / `2`: reduce / increase food regrowth.
- `3`: increase mutation rate; `S`: save; `R`: restart; `T`: toggle signal rings.

Interventions are recorded separately from ordinary simulation events.
Saved worlds can be reopened with `python run_evolution.py --load evolution_world.json`.
A headless run can be started with `python run_evolution.py --headless --ticks 100000`.

**Interpretation note:** the displayed generation is lineage depth (number of
parent-child steps), not a synchronized global generation. This model currently
has simple feed-forward neural controllers, no persistent internal memory,
and no evidence of consciousness or general intelligence. It is an artificial
selection experiment; it does not simulate all of biological evolution.
