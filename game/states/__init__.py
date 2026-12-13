"""Game states: START (title page) → PLAYING (Stage 5, TASKS.md).

The start screen shows the user-supplied full-page `title.png` art with a
pulsing "Press ENTER/SPACE to play" prompt on the left side about two thirds
of the way down. If the title art is missing, a text-only fallback renders on
the level background color instead. PLAYING delegates everything to Playground;
level progression (layout + rotating background per level) lives there too.
"""
from __future__ import annotations

import math

import pygame

from .. import config
from ..playground import Playground

START = "START"
PLAYING = "PLAYING"


class GameManager:
    """Top-level state machine owned by the main loop (testable headlessly)."""

    def __init__(self, assets):
        self.assets = assets
        self.state = START
        self.playground = Playground(assets)
        self.time = 0.0                      # drives the prompt pulse
        font = pygame.font.Font(None, 34)
        self._prompt = font.render("Press ENTER/SPACE to play", True, (255, 255, 255))

    # --------------------------------------------------------------- input ---
    def handle_key(self, key: int) -> bool:
        """Handle a KEYDOWN; returns True when the game should quit."""
        if key == pygame.K_ESCAPE:
            return True
        if self.state == START and key in (pygame.K_RETURN, pygame.K_SPACE):
            self.start_play()
        return False

    def start_play(self) -> None:
        """ENTER/SPACE on the title page begins a fresh run from level 1."""
        self.playground = Playground(self.assets)   # clean slate every run
        self.state = PLAYING

    # ------------------------------------------------------------- updates ---
    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        self.time += dt
        if self.state == PLAYING:
            self.playground.update(dt, keys)

    # ----------------------------------------------------------- rendering ---
    def draw(self, screen: pygame.Surface) -> None:
        if self.state == START:
            self._draw_start(screen)
        else:
            self.playground.draw(screen)

    def _draw_start(self, screen: pygame.Surface) -> None:
        if self.assets.title is not None:
            title = self.assets.title
            if title.get_size() != (config.SCREEN_WIDTH, config.SCREEN_HEIGHT):
                title = pygame.transform.scale(
                    title, (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
            screen.blit(title, (0, 0))
        else:
            # Text-only fallback when title.png is missing.
            screen.fill(config.level_background(0))
            font_big = pygame.font.Font(None, 72)
            msg = font_big.render("AggyWorld", True, (255, 255, 255))
            screen.blit(msg, msg.get_rect(center=(config.SCREEN_WIDTH // 2,
                                                  config.SCREEN_HEIGHT // 3)))

        # Pulsing prompt: left side, ~two thirds of the way down (nudged
        # 20 px UP from that base position per user request).
        self._prompt.set_alpha(int(160 + 95 * math.sin(self.time * 4.0)))
        screen.blit(self._prompt,
                    self._prompt.get_rect(midleft=(32, int(config.SCREEN_HEIGHT * 2 / 3) - 20)))