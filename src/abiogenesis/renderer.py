"""Pygame viewer for saved experiment trajectories."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pygame


class ExperimentViewer:
    WIDTH, HEIGHT = 1120, 760
    BG = (12, 15, 25)
    PANEL = (22, 27, 42)
    TEXT = (225, 230, 242)
    MUTED = (139, 151, 174)
    POSITIVE = (105, 177, 255)
    NEGATIVE = (255, 157, 112)
    ACCENT = (191, 150, 255)

    def __init__(self, results_dir: str | Path = "results") -> None:
        self.results_dir = Path(results_dir)
        index = json.loads((self.results_dir / "index.json").read_text(encoding="utf-8"))
        self.runs = [
            json.loads((self.results_dir / item["file"]).read_text(encoding="utf-8"))
            for item in index["runs"]
        ]
        if not self.runs:
            raise RuntimeError("No saved runs found. Run the experiment survey first.")
        self.run_index = 0
        self.frame_index = 0
        self.playing = True
        self.speed = 1
        self.show_trails = True
        self.show_contacts = True
        self.trails: list[list[tuple[float, float]]] = []
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Digital Abiogenesis — Experiment Viewer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 17)
        self.small = pygame.font.SysFont("consolas", 14)
        self.large = pygame.font.SysFont("consolas", 23, bold=True)
        self.reset_trails()

    def reset_trails(self) -> None:
        count = len(self.runs[self.run_index]["frames"][0]["particles"])
        self.trails = [[] for _ in range(count)]

    def select_run(self, index: int) -> None:
        if 0 <= index < len(self.runs):
            self.run_index = index
            self.frame_index = 0
            self.reset_trails()

    def draw_text(self, text: str, x: int, y: int, color: tuple[int, int, int] | None = None,
                  font: pygame.font.Font | None = None) -> None:
        self.screen.blit((font or self.font).render(text, True, color or self.TEXT), (x, y))

    def draw(self) -> None:
        self.screen.fill(self.BG)
        run = self.runs[self.run_index]
        frames = run["frames"]
        frame = frames[self.frame_index]
        cfg, metrics = run["config"], run["metrics"]
        view = pygame.Rect(24, 76, 740, 620)
        pygame.draw.rect(self.screen, self.PANEL, view, border_radius=12)
        pygame.draw.rect(self.screen, (57, 67, 91), view, 1, border_radius=12)

        scale = min((view.width - 28) / cfg["box_size"], (view.height - 28) / cfg["box_size"])
        ox, oy = view.x + 14, view.y + 14
        if self.show_contacts:
            particles = frame["particles"]
            threshold = cfg["cluster_distance_factor"] * cfg["particle_radius"] * 2
            for i, a in enumerate(particles):
                for j in range(i + 1, len(particles)):
                    b = particles[j]
                    dx = a[0] - b[0]
                    dy = a[1] - b[1]
                    dx -= cfg["box_size"] * round(dx / cfg["box_size"])
                    dy -= cfg["box_size"] * round(dy / cfg["box_size"])
                    if dx * dx + dy * dy <= threshold * threshold:
                        pygame.draw.line(
                            self.screen, (65, 75, 101),
                            (int(ox + a[0] * scale), int(oy + a[1] * scale)),
                            (int(ox + b[0] * scale), int(oy + b[1] * scale)), 1
                        )

        for i, particle in enumerate(frame["particles"]):
            x, y, vx, vy, charge, radius = particle
            point = (int(ox + x * scale), int(oy + y * scale))
            if self.show_trails:
                self.trails[i].append(point)
                if len(self.trails[i]) > 180:
                    self.trails[i].pop(0)
                if len(self.trails[i]) > 1:
                    pygame.draw.lines(self.screen, (48, 58, 78), False, self.trails[i], 1)
            color = self.POSITIVE if charge > 0 else self.NEGATIVE
            r = max(3, int(radius * scale * 0.72))
            pygame.draw.circle(self.screen, color, (int(point[0]), int(point[1])), r)
            pygame.draw.circle(self.screen, (238, 241, 250), (int(point[0]), int(point[1])), r, 1)

        # A subtle border marks the periodic simulation domain.
        pygame.draw.rect(
            self.screen, (79, 91, 119),
            pygame.Rect(int(ox), int(oy), int(cfg["box_size"] * scale), int(cfg["box_size"] * scale)), 1
        )

        self.draw_text("DIGITAL ABIogenesis / STOCHASTIC WORLD", 25, 22, font=self.large)
        self.draw_text(
            f"RUN {self.run_index + 1}/{len(self.runs)}  |  rank #{run['rank']}  |  "
            f"step {frame['step']:,}", 26, 49, self.MUTED, self.small
        )
        px = 790
        pygame.draw.rect(self.screen, self.PANEL, pygame.Rect(782, 76, 314, 620), border_radius=12)
        self.draw_text("EXPERIMENT", px, 96, self.ACCENT, self.large)
        lines = [
            f"Temperature : {cfg['temperature']:.3f}",
            f"Friction    : {cfg['friction']:.3f}",
            f"Seed        : {cfg['seed']}",
            f"Particles   : {cfg['particle_count']}",
            "",
            "OBSERVABLES",
            f"Largest cluster : {frame['largest_cluster']}",
            f"Bound pairs     : {len(frame['bound_pairs'])}",
            f"Persistent     : {frame['persistent_contacts']}",
            f"Kinetic energy : {frame['kinetic_energy']:.3f}",
            "",
            "SHORTLIST SCORE",
            f"Overall      : {metrics['score']:.3f}",
            f"Organization : {metrics['organization']:.3f}",
            f"Persistence  : {metrics['persistence']:.3f}",
            f"Binding      : {metrics['binding']:.3f}",
            "",
            "CONTROLS",
            "SPACE  pause / play",
            "LEFT / RIGHT  frame",
            "UP / DOWN  speed",
            "1 / 2 / 3  choose run",
            "T  trails on/off",
            "C  contact lines on/off",
            "R  restart selected run",
            "ESC  quit",
        ]
        y = 137
        for line in lines:
            color = self.ACCENT if line in ("OBSERVABLES", "SHORTLIST SCORE", "CONTROLS") else self.TEXT
            self.draw_text(line, px, y, color, self.small)
            y += 23

        # Timeline and playback state.
        bar = pygame.Rect(26, 713, 1068, 8)
        pygame.draw.rect(self.screen, (43, 51, 70), bar, border_radius=4)
        progress = self.frame_index / max(1, len(frames) - 1)
        pygame.draw.rect(self.screen, self.ACCENT,
                         pygame.Rect(bar.x, bar.y, int(bar.width * progress), bar.height),
                         border_radius=4)
        state = "PLAYING" if self.playing else "PAUSED"
        self.draw_text(
            f"{state}  |  {self.speed}x  |  frame {self.frame_index + 1}/{len(frames)}",
            27, 731, self.MUTED, self.small
        )
        self.draw_text("Blue: + charge     Orange: - charge", 760, 731, self.MUTED, self.small)
        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        self.playing = not self.playing
                    elif event.key == pygame.K_RIGHT:
                        self.frame_index = min(len(self.runs[self.run_index]["frames"]) - 1,
                                               self.frame_index + 1)
                    elif event.key == pygame.K_LEFT:
                        self.frame_index = max(0, self.frame_index - 1)
                    elif event.key == pygame.K_UP:
                        self.speed = min(16, self.speed * 2)
                    elif event.key == pygame.K_DOWN:
                        self.speed = max(1, self.speed // 2)
                    elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        self.select_run(event.key - pygame.K_1)
                    elif event.key == pygame.K_t:
                        self.show_trails = not self.show_trails
                        self.reset_trails()
                    elif event.key == pygame.K_c:
                        self.show_contacts = not self.show_contacts
                    elif event.key == pygame.K_r:
                        self.frame_index = 0
                        self.reset_trails()
            if self.playing:
                self.frame_index += self.speed
                if self.frame_index >= len(self.runs[self.run_index]["frames"]):
                    self.frame_index = 0
                    self.reset_trails()
            self.draw()
            self.clock.tick(30)
        pygame.quit()


def main(results_dir: str | Path = "results") -> None:
    pygame.init()
    viewer = ExperimentViewer(results_dir)
    viewer.run()
