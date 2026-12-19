"""A small stochastic artificial chemistry.

Molecules are binary strings. The only reaction is ligation: A + B -> AB.
A molecule catalyses ligation when its complete sequence occurs in the proposed
product. Catalysts are not consumed. No replicator or copy operation is seeded.

This is an exploratory toy model, not a model of actual prebiotic chemistry.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import csv
import random
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Config:
    steps: int = 5000
    initial_monomers: int = 80
    monomer_feed_probability: float = 0.85
    max_chain_length: int = 12
    max_population: int = 500
    reaction_trials_per_step: int = 35
    spontaneous_ligation_probability: float = 0.0008
    catalytic_bonus: float = 0.08
    max_reaction_probability: float = 0.95
    decay_probability: float = 0.008
    energy_start: float = 100.0
    energy_regeneration_per_step: float = 3.0
    energy_max: float = 100.0
    energy_cost_per_ligation: float = 1.0
    seed: int = 17

    def validate(self) -> None:
        probabilities = (
            self.monomer_feed_probability,
            self.spontaneous_ligation_probability,
            self.catalytic_bonus,
            self.max_reaction_probability,
            self.decay_probability,
        )
        if any(not 0.0 <= p <= 1.0 for p in probabilities):
            raise ValueError("Probability parameters must be in [0, 1].")
        if self.steps < 1 or self.max_chain_length < 2:
            raise ValueError("steps must be positive and max_chain_length >= 2.")
        if self.max_population < 2 or self.reaction_trials_per_step < 0:
            raise ValueError("Invalid population or reaction-trial limit.")
        if self.initial_monomers < 0:
            raise ValueError("initial_monomers cannot be negative.")


@dataclass
class Simulation:
    config: Config
    population: Counter[str]
    energy: float
    rng: random.Random
    step: int = 0
    total_ligations: int = 0
    catalysed_ligations: int = 0
    first_catalysed_step: int | None = None

    @classmethod
    def create(cls, config: Config | None = None) -> "Simulation":
        config = config or Config()
        config.validate()
        rng = random.Random(config.seed)
        population: Counter[str] = Counter()
        for _ in range(config.initial_monomers):
            population[rng.choice(("0", "1"))] += 1
        return cls(config, population, config.energy_start, rng)

    @property
    def molecule_count(self) -> int:
        return sum(self.population.values())

    @property
    def total_bits(self) -> int:
        return sum(len(molecule) * count for molecule, count in self.population.items())

    def _decay(self) -> None:
        for molecule in list(self.population):
            survivors = sum(
                self.rng.random() >= self.config.decay_probability
                for _ in range(self.population[molecule])
            )
            if survivors:
                self.population[molecule] = survivors
            else:
                del self.population[molecule]

    def _feed_monomers(self) -> None:
        for monomer in ("0", "1"):
            if (self.molecule_count < self.config.max_population
                    and self.rng.random() < self.config.monomer_feed_probability):
                self.population[monomer] += 1

    def _draw_two_substrates(self) -> tuple[str, str] | None:
        if self.molecule_count < 2:
            return None
        molecules = list(self.population.elements())
        first_index = self.rng.randrange(len(molecules))
        first = molecules.pop(first_index)
        second = molecules[self.rng.randrange(len(molecules))]
        return first, second

    def _has_available_catalyst(self, product: str, a: str, b: str) -> bool:
        consumed = Counter((a, b))
        for candidate, count in self.population.items():
            if count - consumed[candidate] > 0 and len(candidate) >= 2:
                if candidate in product:
                    return True
        return False

    def _attempt_ligation(self) -> bool:
        if self.energy < self.config.energy_cost_per_ligation:
            return False
        if self.molecule_count >= self.config.max_population:
            return False
        pair = self._draw_two_substrates()
        if pair is None:
            return False
        a, b = pair
        product = a + b
        if len(product) > self.config.max_chain_length:
            return False

        catalysed = self._has_available_catalyst(product, a, b)
        probability = self.config.spontaneous_ligation_probability
        if catalysed:
            probability += self.config.catalytic_bonus
        probability = min(self.config.max_reaction_probability, probability)
        if self.rng.random() >= probability:
            return False

        self.population[a] -= 1
        self.population[b] -= 1
        for substrate in (a, b):
            if self.population[substrate] == 0:
                del self.population[substrate]
        self.population[product] += 1
        self.energy -= self.config.energy_cost_per_ligation
        self.total_ligations += 1
        if catalysed:
            self.catalysed_ligations += 1
            if self.first_catalysed_step is None:
                self.first_catalysed_step = self.step
        return True

    def snapshot(self, step_ligations: int = 0,
                 step_catalysed: int = 0) -> dict[str, int | float]:
        return {
            "step": self.step,
            "population": self.molecule_count,
            "unique_sequences": len(self.population),
            "polymer_count": sum(
                n for molecule, n in self.population.items() if len(molecule) > 1
            ),
            "long_molecules": sum(
                n for molecule, n in self.population.items() if len(molecule) >= 4
            ),
            "total_bits": self.total_bits,
            "energy": round(self.energy, 4),
            "step_ligations": step_ligations,
            "step_catalysed": step_catalysed,
        }

    def advance(self) -> dict[str, int | float]:
        self.step += 1
        self.energy = min(
            self.config.energy_max,
            self.energy + self.config.energy_regeneration_per_step,
        )
        self._decay()
        self._feed_monomers()
        before_ligations = self.total_ligations
        before_catalysed = self.catalysed_ligations
        for _ in range(self.config.reaction_trials_per_step):
            self._attempt_ligation()
        return self.snapshot(
            self.total_ligations - before_ligations,
            self.catalysed_ligations - before_catalysed,
        )

    def run(self) -> list[dict[str, int | float]]:
        return [self.advance() for _ in range(self.config.steps)]


def write_csv(history: Iterable[dict[str, int | float]],
              destination: str | Path) -> None:
    rows = list(history)
    if not rows:
        return
    with Path(destination).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
