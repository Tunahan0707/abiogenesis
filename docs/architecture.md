# Digital Physics Architecture (v0.2)

## Research aim

Explore whether persistent structures, interaction networks, catalytic-like effects,
and eventually self-maintaining or copying-like processes can arise in a deliberately
simple artificial universe. The aim is not to reproduce terrestrial chemistry or to
make claims about the historical origin of life.

## Design principles

1. **Mechanisms before labels.** Do not assign stability, reactivity, catalysis,
   fitness, or replication to objects. Measure whether such behaviours emerge.
2. **Few universal rules.** Apply the same interaction law to every particle.
3. **No target pattern.** Do not seed templates, replicators, privileged sequences,
   or hand-authored reaction pathways.
4. **Separate laws from observables.** A cluster detector is an analysis tool; it
   must not create bonds or influence dynamics.
5. **Reproducibility.** Every experiment records parameters and a random seed.
6. **Ablations and controls.** Compare charge interaction off/on, different initial
   conditions, and multiple seeds before interpreting a result.

## v0.2: minimal digital microphysics

### Entities

Particles have:

- mass: controls inertia;
- signed charge: controls the sign and magnitude of the charge interaction;
- radius: sets the scale of the repulsive core;
- position and velocity: define the dynamical state.

To isolate the effect of charge, the v0.2 baseline gives every particle the same
mass and radius. Those values are configurable, but particle-to-particle mass/radius
heterogeneity is deferred to controlled follow-up experiments.

There are exactly two charge classes (+1 and -1), with equal counts at initialization
so the starting system is electrically neutral in the model. This is a deliberately
small alphabet of primitive properties, not a claim that real matter has two particle
types. There are no atoms, monomers, bonds, molecules, or catalysts in the state model.

### Space and boundaries

A two-dimensional square with periodic boundaries. The periodic box avoids wall
collisions dominating the first experiment. The system is closed in particle number
and energy in v0.2; matter feed and energy reservoirs are deferred until the baseline
mechanics are checked.

### Interaction law

For each pair, use the sum of:

- a Weeks-Chandler-Andersen repulsive core, preventing collapse/overlap;
- a screened Coulomb-like interaction, with opposite charges attracting and like
  charges repelling.

The law is intentionally artificial and dimensionless. It is not a numerical model
of Maxwell's equations, electrons, nuclei, or real chemical bonds. Pair forces are
central and equal-and-opposite.

### Dynamics

Integrate Newton-like equations with velocity-Verlet. With no thermostat or external
forcing in v0.2, total energy should remain approximately conserved; integration drift
is a numerical error to monitor, not a physical energy source or sink.

### Emergent-structure measurement

A geometric cluster is a connected component in a graph whose edges connect particles
closer than a fixed multiple of their summed radii. This is a proximity measure, not
a bond. Pair-contact durations distinguish fleeting proximity from persistent
geometric contact.

A second, stricter observable marks a nearby pair as instantaneously bound when its
relative kinetic energy plus pair potential is below a negative threshold. In a
many-particle system this two-body energy is not conserved because other particles
can exchange energy with the pair. It is therefore a diagnostic proxy, not a literal
bond or permanent molecular identity.

Track geometric cluster sizes, contact lifetimes, bound-pair counts, largest bound
cluster, kinetic energy, potential energy, and total energy. Validate every structural
metric against the zero-charge control.

## Roadmap and gates

### Phase 0 — verify the engine

- Unit tests: reproducible initialization, neutral starting charge, shared baseline
  mass/radius, pair-force momentum balance, periodic bounds, cluster partition,
  short-run energy drift, and bound-pair control cases.
- Run a small seed sweep and inspect whether numerical instability occurs.
- Do not interpret clustering until the energy and force checks pass.

### Phase 1 — characterize the baseline

- Sweep charge strength, screening length, initial speed, density, and seeds.
- Compare electrostatic strength zero against nonzero as a control.
- Measure cluster-size distributions, contact persistence, and instantaneous bound
  pairs—not just the largest cluster in one final frame.
- Geometric contacts can occur without attraction; do not equate proximity with binding.
- Distinguish transient collisions from long-lived aggregates.

### Phase 2 — open environment

Only after Phase 1 is understood, add independently controlled matter injection and
energy exchange. Keep the particle interaction law unchanged. Measure whether a
non-equilibrium steady state exists and whether structures persist under throughput.

### Phase 3 — internal diversity and interaction complexity

Introduce additional primitive attributes only when a specific hypothesis requires
them. Candidate extensions: continuous charge, multiple interaction channels,
orientation/dipole, internal state, and finite interaction sites. Add one at a time
with controls. Avoid adding arbitrary "catalyst" or "polymer" labels.

### Phase 4 — emergent chemistry-like behaviour

Investigate whether aggregates have reproducible composition, selective association,
metastability, or reaction-like rearrangements. Any proposed measure (stability,
reactivity, catalytic influence) must be operationally defined from trajectories and
counterfactual controls, not assigned as an intrinsic score.

### Phase 5 — persistence, autocatalysis, copying-like dynamics

Only after a nontrivial interaction network exists, test whether it helps produce
components of itself or preserves its organization. Do not insert a copying operator.
Distinguish ordinary aggregation, autocatalysis, self-maintenance, and replication;
they are not synonyms.

## Experimental protocol

- Keep a baseline configuration and never silently change its parameters.
- For every hypothesis, state the predicted observable and a null/control condition.
- Use many seeds; report distributions and uncertainty, not a single attractive run.
- Change one parameter family at a time before testing interactions between factors.
- Save raw time series and exact configuration alongside any plot or summary.
- Preserve earlier model versions as baselines; do not conflate v0.1 artificial ligation
  results with v0.2 particle-world results.

## Known limitations

The model is 2-D, uses dimensionless toy forces, has only two charge classes, and
omits radiation, quantum effects, explicit field dynamics, angular bonding, solvent,
thermal reservoirs, and realistic chemistry. A stable cluster is not life, and
emergent complexity in this model is not evidence that the same process occurred on
Earth.
