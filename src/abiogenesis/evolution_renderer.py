"""Pygame viewer and god-mode controls for EvolutionWorld."""
from __future__ import annotations

import math
from pathlib import Path
import pygame

from .evolution import EvolutionWorld


WIDTH, HEIGHT, PANEL = 1280, 820, 300
BG = (13, 17, 27)
PANEL_BG = (23, 29, 43)
TEXT = (225, 230, 240)
MUTED = (145, 157, 177)
FOOD_COLOR = (92, 190, 115)


def run_renderer(world: EvolutionWorld) -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Artificial Life — God Mode")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 16)
    small = pygame.font.SysFont("consolas", 13)
    selected_id: int | None = None
    speed = 1
    running = True
    paused = False
    show_signals = True
    save_message = ""

    def world_to_screen(x: float, y: float, area: pygame.Rect) -> tuple[int, int]:
        return (area.x + int(x / world.config.width * area.width),
                area.y + int(y / world.config.height * area.height))

    while running:
        clock.tick(60)
        sw, sh = screen.get_size()
        area = pygame.Rect(12, 12, sw - PANEL - 36, sh - 24)
        sidebar = pygame.Rect(sw - PANEL - 12, 12, PANEL, sh - 24)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                elif event.key == pygame.K_SPACE: paused = not paused
                elif event.key == pygame.K_UP: speed = min(100, speed * 2)
                elif event.key == pygame.K_DOWN: speed = max(1, speed // 2)
                elif event.key == pygame.K_f:
                    world.add_food(world.config.width / 2, world.config.height / 2, 5.0)
                elif event.key == pygame.K_g:
                    world.spawn_agent(energy=2.5)
                    world._record_intervention("new_agent_created", source="god")
                elif event.key == pygame.K_e and selected_id is not None:
                    world.bless(selected_id, 2.0)
                elif event.key == pygame.K_m and selected_id is not None:
                    world.mutate_agent(selected_id)
                elif event.key == pygame.K_s:
                    world.save("evolution_world.json")
                    save_message = "Saved: evolution_world.json"
                elif event.key == pygame.K_r:
                    world = EvolutionWorld(world.config)
                    selected_id = None
                elif event.key == pygame.K_t:
                    show_signals = not show_signals
                elif event.key == pygame.K_1:
                    world.change_food_regrowth(0.5)
                elif event.key == pygame.K_2:
                    world.change_food_regrowth(2.0)
                elif event.key == pygame.K_3:
                    world.change_mutation(min(1.0, world.config.mutation_rate * 1.5 + 0.01))
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if area.collidepoint(mx, my):
                    wx = (mx - area.x) / area.width * world.config.width
                    wy = (my - area.y) / area.height * world.config.height
                    if event.button == 1:
                        clicked = None
                        for agent in reversed(world.agents):
                            d, _, _ = world._distance(wx, wy, agent.x, agent.y)
                            if d < 1.5:
                                clicked = agent.id
                                break
                        if clicked is None:
                            world.add_food(wx, wy, 4.0)
                        else:
                            selected_id = clicked
                    elif event.button == 3:
                        world.add_food(wx, wy, 8.0)

        if not paused:
            world.step(speed)

        screen.fill(BG)
        pygame.draw.rect(screen, (18, 25, 37), area, border_radius=8)
        for patch in world.food:
            if patch.amount > 0.025:
                px, py = world_to_screen(patch.x, patch.y, area)
                radius = max(2, int(2 + patch.amount * 2))
                pygame.draw.circle(screen, FOOD_COLOR, (px, py), radius)

        for agent in world.agents:
            px, py = world_to_screen(agent.x, agent.y, area)
            vitality = max(0.25, min(1.0, agent.energy / 4.0))
            color = (int(100 + 120 * vitality), int(115 + 90 * vitality), 235)
            radius = 3 + min(4, agent.generation // 15)
            pygame.draw.circle(screen, color, (px, py), radius)
            if show_signals and abs(agent.signal) > 0.55:
                pygame.draw.circle(screen, (225, 185, 90), (px, py), radius + 3, 1)
            if agent.id == selected_id:
                pygame.draw.circle(screen, (255, 245, 125), (px, py), radius + 5, 2)
                end = (px + int(math.cos(agent.angle) * 15),
                       py + int(math.sin(agent.angle) * 15))
                pygame.draw.line(screen, (255, 245, 125), (px, py), end, 2)

        pygame.draw.rect(screen, PANEL_BG, sidebar, border_radius=8)
        stats = world.statistics()
        lines = [
            ("ARTIFICIAL LIFE / GOD MODE", TEXT),
            ("", TEXT),
            (f"Tick: {world.tick:,}", TEXT),
            (f"Population: {stats['population']}", TEXT),
            (f"Max lineage generation: {stats['max_generation']}", TEXT),
            (f"Mean generation: {stats['mean_generation']}", TEXT),
            (f"Mean energy: {stats['mean_energy']}", TEXT),
            (f"Food remaining: {stats['total_food']}", TEXT),
            (f"Mutation rate: {world.config.mutation_rate:.3f}", TEXT),
            ("", TEXT),
            ("SELECTED AGENT", (255, 225, 130)),
        ]
        selected = world.get_agent(selected_id) if selected_id is not None else None
        if selected:
            lines.extend([
                (f"ID: {selected.id} / parent: {selected.parent_id}", TEXT),
                (f"Generation: {selected.generation}", TEXT),
                (f"Age: {selected.age}", TEXT),
                (f"Energy: {selected.energy:.2f}", TEXT),
                (f"Children: {selected.children}", TEXT),
                (f"Food events: {selected.food_eaten}", TEXT),
                (f"Signal: {selected.signal:+.2f}", TEXT),
            ])
        else:
            lines.append(("Click an agent to inspect it.", MUTED))
        lines.extend([
            ("", TEXT),
            ("GOD CONTROLS", (150, 205, 255)),
            ("SPACE  pause / resume", MUTED),
            ("UP/DOWN  simulation speed", MUTED),
            ("CLICK  select agent / add food", MUTED),
            ("RIGHT CLICK  add food", MUTED),
            ("F  food at world centre", MUTED),
            ("G  create a new agent", MUTED),
            ("E  bless selected (+energy)", MUTED),
            ("M  mutate selected genome", MUTED),
            ("1 / 2  reduce / boost regrowth", MUTED),
            ("3  increase mutation rate", MUTED),
            ("S  save world", MUTED),
            ("R  restart world", MUTED),
            ("T  toggle signal rings", MUTED),
            ("ESC  quit", MUTED),
            ("", TEXT),
            (save_message, (130, 210, 150)),
            ("Interventions are logged.", MUTED),
        ])
        y = sidebar.y + 14
        for label, color in lines:
            if label:
                screen.blit(small.render(label, True, color), (sidebar.x + 14, y))
            y += 20
        pygame.display.flip()
    pygame.quit()
