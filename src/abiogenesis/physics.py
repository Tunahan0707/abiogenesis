"""A minimal 2-D digital-physics sandbox.

This is an intentionally artificial particle world, not a model of real matter.
Particles interact through a short-range repulsive core and screened charge
interaction. No bonds, molecules, catalysts, or replication rules are encoded.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import csv
import math
import random
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class PhysicsConfig:
    particle_count: int = 36
    box_size: float = 18.0
    steps: int = 6000
    dt: float = 0.002
    sample_every: int = 20
    seed: int = 17
    epsilon: float = 1.0
    electrostatic_strength: float = 1.2
    particle_mass: float = 1.0
    particle_radius: float = 0.42
    screening_length: float = 3.0
    initial_speed: float = 0.65
    cluster_distance_factor: float = 1.45
    persistent_contact_steps: int = 100
    bound_energy_threshold: float = 0.05

    def validate(self) -> None:
        if self.particle_count < 2 or self.particle_count % 2 != 0:
            raise ValueError("particle_count must be an even number >= 2 (neutral initial charge).")
        if self.box_size <= 0 or self.dt <= 0:
            raise ValueError("box_size and dt must be positive")
        if self.steps < 1 or self.sample_every < 1:
            raise ValueError("steps and sample_every must be positive")
        if self.epsilon <= 0 or self.screening_length <= 0:
            raise ValueError("epsilon and screening_length must be positive")
        if self.particle_mass <= 0 or self.particle_radius <= 0:
            raise ValueError("particle_mass and particle_radius must be positive")
        if self.electrostatic_strength < 0 or self.initial_speed < 0:
            raise ValueError("strength and initial_speed cannot be negative")
        if self.cluster_distance_factor <= 0 or self.persistent_contact_steps < 1:
            raise ValueError("cluster threshold and persistence steps must be positive")
        if self.bound_energy_threshold < 0:
            raise ValueError("bound_energy_threshold cannot be negative")


@dataclass
class Particle:
    particle_id: int
    mass: float
    radius: float
    charge: float
    x: float
    y: float
    vx: float
    vy: float


@dataclass
class DigitalPhysics:
    config: PhysicsConfig
    particles: list[Particle]
    rng: random.Random
    step: int = 0
    initial_total_energy: float = 0.0
    contact_durations: dict[tuple[int, int], int] = field(default_factory=dict)

    @classmethod
    def create(cls, config: PhysicsConfig | None = None) -> "DigitalPhysics":
        config = config or PhysicsConfig()
        config.validate()
        rng = random.Random(config.seed)
        particles: list[Particle] = []
        charges = [1.0, -1.0] * (config.particle_count // 2)
        rng.shuffle(charges)
        attempts = 0
        while len(particles) < config.particle_count:
            attempts += 1
            if attempts > config.particle_count * 10000:
                raise RuntimeError("Could not place particles; increase box_size")
            radius = config.particle_radius
            x, y = rng.uniform(0, config.box_size), rng.uniform(0, config.box_size)
            if any(math.hypot(cls._minimum_image(x-p.x, config.box_size),
                              cls._minimum_image(y-p.y, config.box_size))
                   < 0.82 * (radius + p.radius) for p in particles):
                continue
            mass = config.particle_mass
            charge = charges[len(particles)]
            angle = rng.uniform(0.0, 2.0 * math.pi)
            speed = config.initial_speed * math.sqrt(rng.random())
            particles.append(Particle(len(particles), mass, radius, charge, x, y,
                                      speed * math.cos(angle), speed * math.sin(angle)))
        sim = cls(config, particles, rng)
        sim.initial_total_energy = sim.total_energy()
        return sim

    @staticmethod
    def _minimum_image(delta: float, box: float) -> float:
        return delta - box * round(delta / box)

    def _pair_terms(self, a: Particle, b: Particle) -> tuple[float, float, float]:
        """Return pair potential and force components on a (Fx, Fy)."""
        dx = self._minimum_image(a.x - b.x, self.config.box_size)
        dy = self._minimum_image(a.y - b.y, self.config.box_size)
        r2 = dx * dx + dy * dy
        if r2 < 1e-16:
            r2 = 1e-16
        r = math.sqrt(r2)
        sigma = a.radius + b.radius
        eps = self.config.epsilon

        # Weeks-Chandler-Andersen repulsive core.
        sr = sigma / r
        sr6 = sr ** 6
        sr12 = sr6 * sr6
        cutoff = (2.0 ** (1.0 / 6.0)) * sigma
        potential = 0.0
        force_mag = 0.0
        if r < cutoff:
            potential += 4.0 * eps * (sr12 - sr6) + eps
            force_mag += 24.0 * eps / r * (2.0 * sr12 - sr6)

        # Screened Coulomb-like interaction; this is not real electromagnetism.
        k = self.config.electrostatic_strength * a.charge * b.charge
        lam = self.config.screening_length
        exp_term = math.exp(-r / lam)
        potential += k * exp_term / r
        force_mag += k * exp_term * (1.0 / (r * r) + 1.0 / (lam * r))
        return potential, force_mag * dx / r, force_mag * dy / r

    def forces_and_potential(self) -> tuple[list[tuple[float, float]], float]:
        forces = [[0.0, 0.0] for _ in self.particles]
        potential = 0.0
        for i, a in enumerate(self.particles):
            for j in range(i + 1, len(self.particles)):
                pair_u, fx, fy = self._pair_terms(a, self.particles[j])
                potential += pair_u
                forces[i][0] += fx
                forces[i][1] += fy
                forces[j][0] -= fx
                forces[j][1] -= fy
        return [(f[0], f[1]) for f in forces], potential

    def kinetic_energy(self) -> float:
        return sum(0.5 * p.mass * (p.vx*p.vx + p.vy*p.vy) for p in self.particles)

    def potential_energy(self) -> float:
        return self.forces_and_potential()[1]

    def total_energy(self) -> float:
        return self.kinetic_energy() + self.potential_energy()

    def _pair_relative_energy(self, a: Particle, b: Particle) -> float:
        pair_potential = self._pair_terms(a, b)[0]
        reduced_mass = (a.mass * b.mass) / (a.mass + b.mass)
        dvx, dvy = a.vx - b.vx, a.vy - b.vy
        relative_kinetic = 0.5 * reduced_mass * (dvx*dvx + dvy*dvy)
        return relative_kinetic + pair_potential

    def bound_pairs(self) -> set[tuple[int, int]]:
        """Instantaneous two-body boundness proxy.

        Only nearby pairs with sufficiently negative relative energy qualify.
        In a many-particle system this pair energy is not conserved because
        other particles can exchange energy with the pair. This is an observable,
        not a bond stored in the simulation state.
        """
        pairs: set[tuple[int, int]] = set()
        threshold = self.config.bound_energy_threshold
        for i, j in self._contact_pairs():
            if self._pair_relative_energy(self.particles[i], self.particles[j]) < -threshold:
                pairs.add((i, j))
        return pairs

    @staticmethod
    def _components_from_edges(n: int, edges: set[tuple[int, int]]) -> list[list[int]]:
        adjacency = [[] for _ in range(n)]
        for i, j in edges:
            adjacency[i].append(j)
            adjacency[j].append(i)
        seen: set[int] = set()
        components: list[list[int]] = []
        for start in range(n):
            if start in seen:
                continue
            stack, component = [start], []
            seen.add(start)
            while stack:
                current = stack.pop()
                component.append(current)
                for neighbor in adjacency[current]:
                    if neighbor not in seen:
                        seen.add(neighbor)
                        stack.append(neighbor)
            components.append(component)
        return components

    def _contact_pairs(self) -> set[tuple[int, int]]:
        pairs: set[tuple[int, int]] = set()
        factor = self.config.cluster_distance_factor
        for i, a in enumerate(self.particles):
            for j in range(i + 1, len(self.particles)):
                b = self.particles[j]
                dx = self._minimum_image(a.x-b.x, self.config.box_size)
                dy = self._minimum_image(a.y-b.y, self.config.box_size)
                limit = factor * (a.radius + b.radius)
                if dx*dx + dy*dy <= limit*limit:
                    pairs.add((i, j))
        return pairs

    def _update_contact_history(self) -> None:
        active = self._contact_pairs()
        self.contact_durations = {pair: age + 1 for pair, age in self.contact_durations.items()
                                  if pair in active}
        for pair in active:
            if pair not in self.contact_durations:
                self.contact_durations[pair] = 1

    def clusters(self) -> list[list[int]]:
        """Connected components under a geometric contact criterion."""
        return self._components_from_edges(len(self.particles), self._contact_pairs())

    def snapshot(self) -> dict[str, int | float]:
        groups = self.clusters()
        sizes = [len(group) for group in groups]
        bound_edges = self.bound_pairs()
        bound_groups = self._components_from_edges(len(self.particles), bound_edges)
        bound_sizes = [len(group) for group in bound_groups]
        return {
            "step": self.step,
            "time": round(self.step * self.config.dt, 6),
            "particles": len(self.particles),
            "cluster_count": sum(size > 1 for size in sizes),
            "largest_cluster": max(sizes, default=0),
            "particles_in_clusters": sum(size for size in sizes if size > 1),
            "active_contacts": len(self.contact_durations),
            "persistent_contacts": sum(age >= self.config.persistent_contact_steps
                                       for age in self.contact_durations.values()),
            "max_contact_duration": max(self.contact_durations.values(), default=0),
            "bound_pair_count": len(bound_edges),
            "largest_bound_cluster": max(bound_sizes, default=0),
            "kinetic_energy": self.kinetic_energy(),
            "potential_energy": self.potential_energy(),
            "total_energy": self.total_energy(),
        }

    def advance(self) -> None:
        forces, _ = self.forces_and_potential()
        half_dt = 0.5 * self.config.dt
        for p, (fx, fy) in zip(self.particles, forces):
            p.vx += half_dt * fx / p.mass
            p.vy += half_dt * fy / p.mass
            p.x = (p.x + self.config.dt * p.vx) % self.config.box_size
            p.y = (p.y + self.config.dt * p.vy) % self.config.box_size
        new_forces, _ = self.forces_and_potential()
        for p, (fx, fy) in zip(self.particles, new_forces):
            p.vx += half_dt * fx / p.mass
            p.vy += half_dt * fy / p.mass
        self.step += 1
        self._update_contact_history()

    def run(self) -> list[dict[str, int | float]]:
        history = [self.snapshot()]
        for _ in range(self.config.steps):
            self.advance()
            if self.step % self.config.sample_every == 0:
                history.append(self.snapshot())
        if history[-1]["step"] != self.step:
            history.append(self.snapshot())
        return history


def write_history(history: Iterable[dict[str, int | float]], path: str | Path) -> None:
    rows = list(history)
    if not rows:
        return
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
