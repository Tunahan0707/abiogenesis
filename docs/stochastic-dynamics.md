# Stochastic Dynamics (v0.3)

## Purpose

Add genuine stochastic transitions to the artificial particle world without
introducing quantum mechanics, measurement, wavefunctions, or expensive state
spaces. The v0.2 deterministic engine remains unchanged and is the control.

## One new mechanism: a thermal environment

Particles retain the same positions, velocities, masses, radii, charges, and
pair interaction law. The only new mechanism is coupling their velocities to
an implicit heat bath through Langevin dynamics:

\[
m_i\,d\mathbf v_i = \mathbf F_i\,dt
- \gamma m_i\mathbf v_i\,dt
+ \sqrt{2\gamma m_i k_BT}\,d\mathbf W_i .
\]

In code, mass is dimensionless and the configured temperature represents
\(k_BT\). The friction term removes kinetic energy; independent Gaussian
kicks return energy. Their strengths are linked by the fluctuation-dissipation
relation, rather than tuned independently.

The integrator uses BAOAB splitting: conservative half-kick, half-drift,
exact Ornstein-Uhlenbeck thermostat update, half-drift, conservative half-kick.
The O step is an exact update for the linear friction-plus-noise part.

## What "stochastic" means here

The transition law contains random variables. The implementation uses Python's
seeded pseudorandom generator, so a run with the same seed and configuration is
reproducible. Different seeds produce different trajectories. This is suitable
for stochastic modelling on ordinary computers; it is not hardware true-random
number generation and does not claim metaphysical indeterminism.

## Why this is the first step

- No measurement problem or quantum state.
- No exponentially growing state vector.
- One added mechanism, with a standard mathematical interpretation.
- Existing forces and observables are reused.
- The heat bath creates an open-system setting where energy can flow in and out.

## What is not being claimed

A thermal kick is not an explanation of life or a built-in source of organization.
Noise can disrupt structures as well as help particles cross barriers. Whether
persistent organization appears is an experimental question.

## First experiments

1. Compare deterministic v0.2 and stochastic v0.3 with identical initial
   conditions and interaction parameters.
2. Sweep temperature and friction separately across multiple seeds.
3. Measure cluster-size distributions, contact lifetimes, bound-pair counts,
   and kinetic-energy statistics over time.
4. Include zero-charge controls. If aggregates appear only with attraction,
   that is evidence about this model's interaction law, not about terrestrial
   abiogenesis.
5. Test whether any persistent structure survives perturbations; do not equate
   a long-lived cluster with replication or life.

## Numerical and conceptual checks

- Same seed/configuration must reproduce the same trajectory.
- Different seeds should generally diverge.
- At zero temperature, the thermostat step damps velocities.
- At nonzero temperature, random kicks oppose damping.
- Total mechanical energy is not conserved: the heat bath exchanges energy
  with the particle system. This is intentional, not integration drift.
