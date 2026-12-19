"""Stochastic particle dynamics using a Langevin heat bath.

The random process is algorithmic (seeded PRNG), so runs are reproducible.
The model is stochastic in its mathematical transition law, not a claim of
hardware-level or metaphysical indeterminism.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .physics import DigitalPhysics, PhysicsConfig


@dataclass(frozen=True)
class LangevinConfig(PhysicsConfig):
    """Particle-world settings plus a simple implicit thermal environment."""

    temperature: float = 0.35
    friction: float = 1.0

    def validate(self) -> None:
        super().validate()
        if self.temperature < 0:
            raise ValueError("temperature cannot be negative")
        if self.friction < 0:
            raise ValueError("friction cannot be negative")


@dataclass
class LangevinPhysics(DigitalPhysics):
    """BAOAB Langevin integrator over the v0.2 interaction law.

    B: half force kick; A: half drift; O: exact Ornstein-Uhlenbeck
    thermostat step; A: half drift; B: half force kick.
    """

    config: LangevinConfig

    def advance(self) -> None:
        dt = self.config.dt
        half_dt = 0.5 * dt
        forces, _ = self.forces_and_potential()

        # B: conservative force half-kick.
        for p, (fx, fy) in zip(self.particles, forces):
            p.vx += half_dt * fx / p.mass
            p.vy += half_dt * fy / p.mass

        # A: drift for half a timestep.
        for p in self.particles:
            p.x = (p.x + half_dt * p.vx) % self.config.box_size
            p.y = (p.y + half_dt * p.vy) % self.config.box_size

        # O: exact stochastic/friction update for a Langevin heat bath.
        decay = math.exp(-self.config.friction * dt)
        for p in self.particles:
            variance = (1.0 - decay * decay) * self.config.temperature / p.mass
            noise_scale = math.sqrt(max(0.0, variance))
            p.vx = decay * p.vx + noise_scale * self.rng.gauss(0.0, 1.0)
            p.vy = decay * p.vy + noise_scale * self.rng.gauss(0.0, 1.0)

        # A: second half drift.
        for p in self.particles:
            p.x = (p.x + half_dt * p.vx) % self.config.box_size
            p.y = (p.y + half_dt * p.vy) % self.config.box_size

        # B: second conservative force half-kick.
        new_forces, _ = self.forces_and_potential()
        for p, (fx, fy) in zip(self.particles, new_forces):
            p.vx += half_dt * fx / p.mass
            p.vy += half_dt * fy / p.mass

        self.step += 1
        self._update_contact_history()
