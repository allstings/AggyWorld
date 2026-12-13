"""Level layouts and platform rendering for AggyWorld.

The playfield is 608x800 px = exactly 19 x 25 tiles at 32 px (PLANNING.md).
Platform rows are given top-down: row 0 is the topmost tile row, row 24 the bottom.

Per PLANNING.md/TASKS.md Stage 1, each platform's visual rendering is randomly
composed of 1-, 2- or 3-tile-wide brick segments (variant chosen from the
`bricksheet.png` sheet), but collision always treats a platform as ONE solid
span regardless of its visual segmentation.
"""
from __future__ import annotations

import random

import pygame

from . import config


class Platform:
    """A static, one-way-solid brick span defined in tile coordinates."""

    def __init__(self, row: int, col: int, width_tiles: int, variants: list[pygame.Surface]):
        self.row = row
        self.col = col
        self.width_tiles = width_tiles
        # Solid collision rect for the whole span (px).
        self.rect = pygame.Rect(col * config.TILE_SIZE, row * config.TILE_SIZE,
                                width_tiles * config.TILE_SIZE, config.TILE_SIZE)
        # Visual segmentation: random 1-3 tile chunks, each filled with a random
        # brick variant. Every tile of the span gets a brick; chunk size only
        # controls how many adjacent tiles share one variant.
        self.segments: list[tuple[int, int, int]] = []  # (tile_offset, tile_count, variant_index)
        offset = 0
        while offset < width_tiles:
            count = min(width_tiles - offset, random.randint(1, 3))
            variant = random.randrange(len(variants))
            self.segments.append((offset, count, variant))
            offset += count

    def draw(self, screen: pygame.Surface, variants: list[pygame.Surface],
             variant_margins: list[tuple[int, int]] | None = None) -> None:
        for tile_offset, count, variant in self.segments:
            brick = variants[variant]
            # Shift up by the sprite's transparent top margin so the visible
            # brick surface sits exactly on the collision rect's top edge.
            dy = 0
            if variant_margins is not None:
                dy = -variant_margins[variant][0]
            y = self.row * config.TILE_SIZE + dy
            for i in range(count):
                x = (self.col + tile_offset + i) * config.TILE_SIZE
                screen.blit(brick, (x, y))


class Level:
    """A single-screen level: platform layout + randomised brick rendering."""

    # Layout for the first playground level (tile coords, top-down rows).
    # All vertical gaps are <= 3 tiles so every platform is reachable with
    # one jump; tuning of jump physics/distance comes later in the process.
    LAYOUT_0 = [
        (24, 0, 19),    # ground floor (full width)
        (21, 2, 5),     # lower left shelf
        (21, 12, 6),    # lower right shelf
        (18, 7, 5),     # mid-center ledge
        (15, 1, 4),     # mid-left
        (15, 13, 5),    # mid-right
        (12, 6, 6),     # upper-center
        (9, 2, 4),      # high left
        (9, 12, 5),     # high right
        (6, 7, 4),      # top center perch
    ]

    # Second layout (Stage 5): same row structure so every platform stays
    # within one jump of the row below, but a different column distribution
    # for a visibly distinct playing field.
    LAYOUT_1 = [
        (24, 0, 19),    # ground floor (full width)
        (21, 1, 5),     # lower left shelf
        (21, 10, 7),    # lower right-center shelf
        (18, 5, 6),     # mid-center ledge
        (15, 0, 4),     # far mid-left
        (15, 12, 5),    # mid-right
        (12, 3, 5),     # upper left-center
        (12, 11, 6),    # upper right
        (9, 0, 4),      # high far-left
        (9, 14, 4),     # high right
        (6, 9, 4),      # top perch (right of center)
    ]

    # Layouts cycled by level index (Stage 5 progression).
    LAYOUTS = [LAYOUT_0, LAYOUT_1]

    @property
    def spawn_point(self) -> tuple[int, int]:
        """Ground line (px y) and x where the hero starts standing.

        `Player.reset()` places the rect so its BOTTOM sits exactly on this
        ground line — i.e. feet flush with the top of row 24, no spawn drop.
        """
        return (9 * config.TILE_SIZE, 24 * config.TILE_SIZE)  # tile col 9; ground surface = top of row 24

    def __init__(self, brick_variants: list[pygame.Surface],
                 brick_margins: list[tuple[int, int]] | None = None,
                 layout: list[tuple[int, int, int]] | None = None):
        self.platforms = [Platform(row, col, width, brick_variants)
                          for (row, col, width) in (layout or self.LAYOUT_0)]
        self.brick_margins = brick_margins

    def draw(self, screen: pygame.Surface, brick_variants: list[pygame.Surface]) -> None:
        for platform in self.platforms:
            platform.draw(screen, brick_variants, self.brick_margins)