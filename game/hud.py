"""Heads-up display: heart row reflecting current lives (Stage 3)."""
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