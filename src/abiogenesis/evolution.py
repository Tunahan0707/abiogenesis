"""Artificial-life sandbox: evolving neural agents and external world interventions.

This is an intentionally simple toy ecosystem, not a model of biological
evolution in full. Selection emerges from energy acquisition, survival and
reproduction; no behaviour is assigned a fitness score.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
import random
from typing import Any


@dataclass
class WorldConfig:
    width: float = 100.0
    height: float = 70.0
    population: int = 100
    food_patches: int = 180
    mutation_rate: float = 0.08
    mutation_scale: float = 0.22
    max_population: int = 350
    seed: int = 17


@dataclass
class Food:
    x: float
    y: float
    amount: float = 1.0
    capacity: float = 1.0
    regrowth: float = 0.008


@dataclass
class Agent:
    id: int
    x: float
    y: float
    angle: float
    energy: float
    genome: list[float]
    generation: int = 0
    parent_id: int | None = None
    age: int = 0
    signal: float = 0.0
    alive: bool = True
    food_eaten: int = 0
    children: int = 0


class EvolutionWorld:
    """Continuous-generation world with inheritable neural controllers."""

    INPUTS = 8
    OUTPUTS = 4
    GENOME_SIZE = INPUTS * OUTPUTS

    def __init__(self, config: WorldConfig | None = None):
        self.config = config or WorldConfig()
        self.rng = random.Random(self.config.seed)
        self.tick = 0
        self.next_id = 1
        self.agents: list[Agent] = []
        self.food: list[Food] = []
        self.history: list[dict[str, Any]] = []
        self.interventions: list[dict[str, Any]] = []
        self.paused = False
        self._initialise()

    def _initialise(self) -> None:
        for _ in range(self.config.food_patches):
            self.food.append(Food(
                self.rng.random() * self.config.width,
                self.rng.random() * self.config.height,
            ))
        for _ in range(self.config.population):
            self.spawn_agent()

    def _wrap(self, x: float, y: float) -> tuple[float, float]:
        return x % self.config.width, y % self.config.height

    def _distance(self, ax: float, ay: float, bx: float, by: float) -> tuple[float, float, float]:
        dx, dy = bx - ax, by - ay
        if dx > self.config.width / 2: dx -= self.config.width
        if dx < -self.config.width / 2: dx += self.config.width
        if dy > self.config.height / 2: dy -= self.config.height
        if dy < -self.config.height / 2: dy += self.config.height
        return math.hypot(dx, dy), dx, dy

    def spawn_agent(self, x: float | None = None, y: float | None = None,
                    genome: list[float] | None = None, generation: int = 0,
                    parent_id: int | None = None, energy: float = 2.0) -> Agent:
        agent = Agent(
            id=self.next_id,
            x=self.rng.random() * self.config.width if x is None else x % self.config.width,
            y=self.rng.random() * self.config.height if y is None else y % self.config.height,
            angle=self.rng.random() * math.tau,
            energy=energy,
            genome=list(genome) if genome is not None else [
                self.rng.gauss(0.0, 0.45) for _ in range(self.GENOME_SIZE)
            ],
            generation=generation,
            parent_id=parent_id,
        )
        self.next_id += 1
        self.agents.append(agent)
        return agent

    def add_food(self, x: float, y: float, amount: float = 1.0) -> None:
        self.food.append(Food(x % self.config.width, y % self.config.height,
                              amount=max(0.0, amount), capacity=max(1.0, amount)))
        self._record_intervention("food_added", x=x, y=y, amount=amount)

    def change_food_regrowth(self, factor: float) -> None:
        for patch in self.food:
            patch.regrowth = min(0.05, max(0.0, patch.regrowth * factor))
        self._record_intervention("food_regrowth_changed", factor=factor)

    def change_mutation(self, rate: float) -> None:
        self.config.mutation_rate = min(1.0, max(0.0, rate))
        self._record_intervention("mutation_rate_changed", rate=self.config.mutation_rate)

    def bless(self, agent_id: int, energy: float) -> bool:
        agent = self.get_agent(agent_id)
        if agent is None: return False
        agent.energy += energy
        self._record_intervention("energy_changed", agent_id=agent_id, amount=energy)
        return True

    def mutate_agent(self, agent_id: int, strength: float = 0.8) -> bool:
        agent = self.get_agent(agent_id)
        if agent is None: return False
        agent.genome = self._mutated(agent.genome, rate=0.35, scale=strength)
        self._record_intervention("genome_mutated", agent_id=agent_id, strength=strength)
        return True

    def relocate_agent(self, agent_id: int, x: float, y: float) -> bool:
        agent = self.get_agent(agent_id)
        if agent is None: return False
        agent.x, agent.y = self._wrap(x, y)
        self._record_intervention("agent_relocated", agent_id=agent_id, x=x, y=y)
        return True

    def get_agent(self, agent_id: int) -> Agent | None:
        return next((a for a in self.agents if a.id == agent_id and a.alive), None)

    def _record_intervention(self, kind: str, **details: Any) -> None:
        self.interventions.append({"tick": self.tick, "kind": kind, **details})

    def _mutated(self, genome: list[float], rate: float | None = None,
                 scale: float | None = None) -> list[float]:
        rate = self.config.mutation_rate if rate is None else rate
        scale = self.config.mutation_scale if scale is None else scale
        child = []
        for gene in genome:
            if self.rng.random() < rate:
                gene += self.rng.gauss(0.0, scale)
            child.append(max(-4.0, min(4.0, gene)))
        return child

    def _nearest_food(self, agent: Agent) -> tuple[float, float]:
        best = None
        best_d = float("inf")
        for patch in self.food:
            if patch.amount <= 0.02: continue
            d, dx, dy = self._distance(agent.x, agent.y, patch.x, patch.y)
            if d < best_d:
                best_d, best = d, (dx, dy)
        if best is None: return 0.0, 0.0
        scale = max(1.0, best_d)
        return best[0] / scale, best[1] / scale

    def _nearest_agent(self, agent: Agent, snapshot: list[Agent]) -> tuple[float, float, float]:
        best = None
        best_d = 12.0
        for other in snapshot:
            if other.id == agent.id: continue
            d, dx, dy = self._distance(agent.x, agent.y, other.x, other.y)
            if d < best_d:
                best_d, best = d, (dx, dy, other.signal)
        if best is None: return 0.0, 0.0, 0.0
        return best[0] / 12.0, best[1] / 12.0, best[2]

    def _controller(self, agent: Agent, inputs: list[float]) -> list[float]:
        outputs = []
        for row in range(self.OUTPUTS):
            offset = row * self.INPUTS
            value = sum(agent.genome[offset + i] * inputs[i] for i in range(self.INPUTS))
            outputs.append(math.tanh(value))
        return outputs

    def step(self, count: int = 1) -> None:
        for _ in range(count):
            self._step_once()

    def _step_once(self) -> None:
        self.tick += 1
        for patch in self.food:
            patch.amount = min(patch.capacity, patch.amount + patch.regrowth)

        snapshot = [a for a in self.agents if a.alive]
        actions: list[tuple[Agent, float, float, float, float]] = []
        for agent in snapshot:
            agent.age += 1
            food_dx, food_dy = self._nearest_food(agent)
            near, other_dx, other_dy, other_signal = self._nearest_agent(agent, snapshot)
            inputs = [
                1.0, food_dx, food_dy, other_dx, other_dy,
                other_signal, min(1.0, agent.energy / 4.0),
                self.rng.uniform(-1.0, 1.0),
            ]
            turn, thrust, signal, reproduce = self._controller(agent, inputs)
            actions.append((agent, turn, thrust, signal, reproduce))

        newborns: list[Agent] = []
        for agent, turn, thrust, signal, reproduce in actions:
            agent.angle += turn * 0.22
            speed = (thrust + 1.0) * 0.11
            agent.x, agent.y = self._wrap(
                agent.x + math.cos(agent.angle) * speed,
                agent.y + math.sin(agent.angle) * speed,
            )
            agent.signal = signal
            agent.energy -= 0.006 + speed * 0.018
            # Food is a local resource, not a preassigned target or reward label.
            for patch in self.food:
                if patch.amount > 0.03:
                    d, _, _ = self._distance(agent.x, agent.y, patch.x, patch.y)
                    if d < 1.25:
                        eaten = min(0.035, patch.amount)
                        patch.amount -= eaten
                        agent.energy += eaten * 1.8
                        if eaten > 0.01: agent.food_eaten += 1
                        break
            if agent.energy <= 0 or agent.age > 2600:
                agent.alive = False
                continue
            if (reproduce > -0.15 and agent.energy >= 3.4
                    and len(snapshot) + len(newborns) < self.config.max_population):
                child_energy = agent.energy * 0.42
                agent.energy -= child_energy
                agent.children += 1
                newborns.append(self.spawn_agent(
                    x=agent.x + self.rng.uniform(-1.0, 1.0),
                    y=agent.y + self.rng.uniform(-1.0, 1.0),
                    genome=self._mutated(agent.genome),
                    generation=agent.generation + 1,
                    parent_id=agent.id,
                    energy=child_energy,
                ))

        self.agents = [a for a in self.agents if a.alive]
        if newborns:
            # spawn_agent appends to self.agents; dead agents are removed above.
            pass
        if self.tick % 100 == 0:
            self.history.append(self.statistics())
            if len(self.history) > 10000: self.history = self.history[-10000:]

    def statistics(self) -> dict[str, Any]:
        alive = [a for a in self.agents if a.alive]
        generations = [a.generation for a in alive]
        return {
            "tick": self.tick,
            "population": len(alive),
            "max_generation": max(generations, default=0),
            "mean_generation": round(sum(generations) / max(1, len(generations)), 3),
            "mean_energy": round(sum(a.energy for a in alive) / max(1, len(alive)), 3),
            "mean_age": round(sum(a.age for a in alive) / max(1, len(alive)), 2),
            "total_food": round(sum(f.amount for f in self.food), 3),
            "lineages": len({a.parent_id for a in alive if a.parent_id is not None}),
        }

    def save(self, path: str | Path) -> None:
        payload = {
            "config": asdict(self.config), "tick": self.tick, "next_id": self.next_id,
            "agents": [asdict(a) for a in self.agents],
            "food": [asdict(f) for f in self.food],
            "history": self.history, "interventions": self.interventions,
            "rng_state": self.rng.getstate(),
        }
        Path(path).write_text(json.dumps(payload), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "EvolutionWorld":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        world = cls.__new__(cls)
        world.config = WorldConfig(**data["config"])
        world.rng = random.Random()
        world.rng.setstate(_tuple_tree(data["rng_state"]))
        world.tick, world.next_id = data["tick"], data["next_id"]
        world.agents = [Agent(**a) for a in data["agents"]]
        world.food = [Food(**f) for f in data["food"]]
        world.history, world.interventions = data["history"], data["interventions"]
        world.paused = False
        return world


def _tuple_tree(value: Any) -> Any:
    return tuple(_tuple_tree(v) for v in value) if isinstance(value, list) else value
