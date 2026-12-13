"""Heads-up display: hearts, live score and sun-bonus timer.

Hearts reflect current lives (Stage 3); the score readout shows points
against the level target and the bonus countdown appears while the sun
super-power-up is active (Stage 4).
"""
from __future__ import annotations

import pygame

from . import config


def _lost_variant(heart: pygame.Surface) -> pygame.Surface:
    """Darkened copy of a heart sprite for empty life slots."""
    lost = heart.copy()
    # Multiply RGB only; alpha channel (transparency) is preserved.
    lost.fill((60, 60, 70), special_flags=pygame.BLEND_RGB_MULT)
    return lost


def draw_hearts(screen: pygame.Surface, assets, hearts: int) -> None:
    """Draw the full heart row at top-left; spent hearts appear darkened."""
    heart = assets.heart
    lost = _lost_variant(heart)
    x = 8
    y = 6
    for i in range(config.START_HEARTS):
        sprite = heart if i < hearts else lost
        screen.blit(sprite, (x, y))
        x += config.TILE_SIZE + 4


def draw_lives(screen: pygame.Surface, lives: int) -> None:
    """Lives readout under the hearts row (Refinement stage).

    Text form per user request, e.g. "3 Lives Left" — one life is lost each
    time all hearts are exhausted; losing all three ends the run.
    """
    font = pygame.font.Font(None, 26)
    text = font.render(f"{lives} Lives Left", True, (255, 255, 255))
    screen.blit(text, (8, 42))


def draw_score(screen: pygame.Surface, score: int, target: int) -> None:
    """Live score readout at top-right: current points vs level target."""
    font = pygame.font.Font(None, 30)
    text = font.render(f"Score {score} / {target}", True, (255, 255, 255))
    screen.blit(text, text.get_rect(topright=(config.SCREEN_WIDTH - 8, 12)))


def draw_bonus_timer(screen: pygame.Surface, seconds_left: float) -> None:
    """Sun-bonus countdown centred under the hearts/score row."""
    font = pygame.font.Font(None, 30)
    text = font.render(f"SUN BONUS  {seconds_left:.0f}s", True, (255, 215, 80))
    screen.blit(text, text.get_rect(midtop=(config.SCREEN_WIDTH // 2, 46)))


class ScorePopups:
    """Transient floating pickup feedback (Stage 6 juice).

    Each popup is a short-lived text label that drifts upward and fades out —
    used for rainbow "+1000" gains and the "SUN POWER!" banner.
    """

    RISE_SPEED = 45.0        # px/s upward drift
    LIFETIME = 1.0           # seconds before fully faded

    def __init__(self):
        self.items: list[list] = []       # [surface, x, y, age]
        self._font = pygame.font.Font(None, 32)

    def add(self, text: str, x: int, y: int, color=(255, 255, 255)) -> None:
        surf = self._font.render(text, True, color)
        # Keep popups on-screen horizontally.
        x = max(4, min(x, config.SCREEN_WIDTH - surf.get_width() - 4))
        self.items.append([surf, float(x), float(y), 0.0])

    def update(self, dt: float) -> None:
        kept = []
        for item in self.items:
            item[3] += dt
            if item[3] < self.LIFETIME:
                item[2] -= self.RISE_SPEED * dt
                kept.append(item)
        self.items = kept

    def draw(self, screen: pygame.Surface) -> None:
        for surf, x, y, age in self.items:
            alpha = int(255 * (1.0 - age / self.LIFETIME))
            surf.set_alpha(alpha)
            screen.blit(surf, (int(x), int(y)))