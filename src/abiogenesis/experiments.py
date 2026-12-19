"""Run a multi-axis parameter survey and retain interesting trajectories.

The ranking is an exploratory viewing heuristic, not a definition of life or
a scientific fitness function. All raw candidate scores are written to JSON.
"""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

from .stochastic import LangevinConfig, LangevinPhysics


def _frame(sim: LangevinPhysics) -> dict[str, Any]:
    return {
        "step": sim.step,
        "particles": [
            [p.x, p.y, p.vx, p.vy, p.charge, p.radius]
            for p in sim.particles
        ],
        "largest_cluster": max((len(c) for c in sim.clusters()), default=1),
        "bound_pairs": [list(pair) for pair in sorted(sim.bound_pairs())],
        "persistent_contacts": sum(
            age >= sim.config.persistent_contact_steps
            for age in sim.contact_durations.values()
        ),
        "kinetic_energy": sim.kinetic_energy(),
    }


def _score(frames: list[dict[str, Any]], particle_count: int) -> dict[str, float]:
    """Reward persistent, nontrivial organization; penalize total collapse."""
    if not frames:
        return {"score": 0.0, "organization": 0.0, "persistence": 0.0, "binding": 0.0}
    largest = [f["largest_cluster"] / particle_count for f in frames]
    # A large cluster is interesting, but a single system-wide clump is not
    # automatically considered better than several persistent substructures.
    # Prefer an intermediate cluster fraction; a single system-wide clump is
    # not automatically rewarded over several smaller persistent structures.
    organization = sum(max(0.0, 1.0 - abs(x - 0.45) / 0.55)
                       for x in largest) / len(largest)
    persistence = sum(
        min(f["persistent_contacts"] / max(1, particle_count), 1.0)
        for f in frames
    ) / len(frames)
    binding = sum(
        min(len(f["bound_pairs"]) / max(1, particle_count // 2), 1.0)
        for f in frames
    ) / len(frames)
    score = 0.50 * organization + 0.30 * persistence + 0.20 * binding
    return {
        "score": round(score, 6),
        "organization": round(organization, 6),
        "persistence": round(persistence, 6),
        "binding": round(binding, 6),
    }


def run_survey(
    output_dir: str | Path = "results",
    *,
    particle_count: int = 48,
    steps: int = 2400,
    sample_every: int = 20,
    seeds: tuple[int, ...] = (17, 29, 43, 71),
    temperatures: tuple[float, ...] = (0.08, 0.25, 0.65),
    frictions: tuple[float, ...] = (0.5, 1.2),
    electrostatic_strengths: tuple[float, ...] = (0.6, 1.2, 2.0),
) -> Path:
    """Run a reproducible survey and save the top three complete trajectories."""
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    candidates: list[dict[str, Any]] = []
    total = len(seeds) * len(temperatures) * len(frictions) * len(electrostatic_strengths)
    completed = 0

    # Scale the box with sqrt(N) to preserve the original number density.
    box_size = 14.0 * (particle_count / 24.0) ** 0.5

    for strength in electrostatic_strengths:
        for temperature in temperatures:
            for friction in frictions:
                for seed in seeds:
                    config = LangevinConfig(
                        particle_count=particle_count,
                        box_size=box_size,
                        steps=steps,
                        dt=0.002,
                        sample_every=sample_every,
                        seed=seed,
                        electrostatic_strength=strength,
                        screening_length=3.0,
                        initial_speed=0.65,
                        temperature=temperature,
                        friction=friction,
                        persistent_contact_steps=80,
                    )
                    sim = LangevinPhysics.create(config)
                    frames = [_frame(sim)]
                    for step in range(1, steps + 1):
                        sim.advance()
                        if step % sample_every == 0 or step == steps:
                            frames.append(_frame(sim))
                    metrics = _score(frames, particle_count)
                    candidates.append({
                        "config": asdict(config),
                        "metrics": metrics,
                        "frames": frames,
                    })
                    completed += 1
                    print(
                        f"[{completed:02d}/{total:02d}] strength={strength:.2f} "
                        f"T={temperature:.2f} "
                        f"friction={friction:.2f} seed={seed} "
                        f"score={metrics['score']:.3f}"
                    )

    candidates.sort(key=lambda item: item["metrics"]["score"], reverse=True)
    index = {
        "format_version": 1,
        "description": (
            "Heuristic shortlist for visual inspection; scores do not identify "
            "life, replication, or scientifically meaningful fitness."
        ),
        "runs": [],
    }
    for rank, candidate in enumerate(candidates[:3], start=1):
        filename = f"interesting_run_{rank}.json"
        payload = {
            "rank": rank,
            "config": candidate["config"],
            "metrics": candidate["metrics"],
            "frames": candidate["frames"],
        }
        (destination / filename).write_text(
            json.dumps(payload, separators=(",", ":")), encoding="utf-8"
        )
        index["runs"].append({
            "rank": rank,
            "file": filename,
            "config": candidate["config"],
            "metrics": candidate["metrics"],
        })
    (destination / "index.json").write_text(
        json.dumps(index, indent=2), encoding="utf-8"
    )
    return destination / "index.json"
