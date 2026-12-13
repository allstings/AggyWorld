"""Rain cloud enemies and the rain particle system (Stage 2, TASKS.md).

Per PLANNING.md: clouds are arranged randomly vertically on the playfield,
patrol horizontally (left->right / right->left), reverse at screen borders,
and continuously emit rain droplets downward. Droplets despawn when they hit
a platform/ground or leave the screen. No damage yet — that is Stage 3.
"""
from __future__ import annotations

import random

import pygame

from . import config


class Cloud:
    """A patrolling rain cloud with a fixed emission rate."""

    WIDTH = config.TILE_SIZE
    HEIGHT = config.TILE_SIZE

    def __init__(self, x: float, y: float, assets,
                 speed_range: tuple[float, float] | None = None):
        self.assets = assets
        self.x = float(x)
        self.y = float(y)
        self.direction = random.choice((-1, 1))          # -1 leftward, +1 rightward
        lo, hi = speed_range or (config.CLOUD_MIN_SPEED, config.CLOUD_MAX_SPEED)
        self.speed = random.uniform(lo, hi)
        self.anim_time = random.uniform(0.0, 1.0)       # desynchronise animations
        self.rain_timer = random.uniform(0.0, config.RAIN_INTERVAL)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.WIDTH, self.HEIGHT)

    def update(self, dt: float, rain_system: "RainSystem") -> None:
        # Horizontal patrol with border bounce.
        self.x += self.direction * self.speed * dt
        if self.x <= 0:
            self.x = 0.0
            self.direction = 1
        elif self.x >= config.SCREEN_WIDTH - self.WIDTH:
            self.x = float(config.SCREEN_WIDTH - self.WIDTH)
            self.direction = -1

        # Animation + rain emission.
        self.anim_time += dt * config.CLOUD_ANIM_FPS
        self.rain_timer -= dt
        while self.rain_timer <= 0.0:
            self.rain_timer += config.RAIN_INTERVAL
            rain_system.spawn(self.emission_point())

    def emission_point(self) -> tuple[float, float]:
        """Where a droplet leaves the cloud (random x across its width)."""
        return (self.x + random.uniform(4.0, self.WIDTH - 8.0),
                self.y + self.HEIGHT - 6.0)

    def draw(self, screen: pygame.Surface) -> None:
        frames = self.assets.cloud_anim
        margins = self.assets.cloud_anim_margins
        idx = int(self.anim_time) % len(frames)
        frame = frames[idx]
        if self.direction < 0:                          # face travel direction
            frame = pygame.transform.flip(frame, True, False)
        # Shift up by the frame's transparent top margin so the visible cloud
        # sits exactly at its patrol rect position.
        screen.blit(frame, (int(round(self.x)), int(round(self.y)) - margins[idx][0]))


class RainSystem:
    """All falling rain droplets, with a hard cap on active particles."""

    def __init__(self):
        self.drops: list[list[float]] = []            # [x, y, speed] per drop
        self._surface: pygame.Surface | None = None

    def spawn(self, point: tuple[float, float]) -> None:
        if len(self.drops) >= config.MAX_RAIN_DROPS:  # performance hard cap
            return
        x, y = point
        speed = config.RAIN_FALL_SPEED * random.uniform(0.85, 1.15)
        self.drops.append([x, y, speed])

    def update(self, dt: float, platforms) -> None:
        kept: list[list[float]] = []
        for drop in self.drops:
            drop[1] += drop[2] * dt                   # fall downward
            x, y = drop[0], drop[1]
            if y > config.SCREEN_HEIGHT:             # left the playfield
                continue
            # Despawn on hitting a platform/ground surface.
            hit = False
            for p in platforms:
                r = p.rect
                if r.left <= x < r.right and r.top <= y < r.bottom:
                    hit = True
                    break
            if not hit:
                kept.append(drop)
        self.drops = kept

    def draw(self, screen: pygame.Surface, drop_surface: pygame.Surface) -> None:
        for x, y, _ in self.drops:
            screen.blit(drop_surface, (int(round(x)) - 8, int(round(y)) - 8))


def spawn_clouds(count: int, assets, platforms, player_spawn: tuple[int, int],
                 speed_range: tuple[float, float] | None = None) -> list[Cloud]:
    """Create clouds at random vertical positions in platform-free horizontal bands.

    Because clouds patrol the full screen width, a cloud must never share a
    horizontal plane (vertical band) with any platform — otherwise it would fly
    through bricks. Candidates are therefore rejected unless their entire
    full-width sweep clears every platform's vertical band (with margin), so
    clouds only ever exist in the open bands above/below platform rows.
    Clouds also avoid the area directly above the hero's spawn point so the
    player never starts under an immediate rain column, and they never spawn
    near the bottom of the screen: a cloud must sit at least one horizontal
    plane (one tile row) ABOVE the lowest surface — i.e. above the ground line
    where the player spawns — so enemies always start on a plane higher up.
    At most CLOUD_MAX_PER_PLANE clouds may share any horizontal plane, to
    avoid enemy bunching. Each open vertical band counts as one plane regardless
    of its height (e.g. the whole region above the topmost platform row).
    """
    margin = config.CLOUD_SPAWN_MARGIN
    # Lowest surface in the level (the ground floor the hero stands on).
    lowest_top = max(p.rect.top for p in platforms)
    # Open vertical ranges between merged platform bands — each range is ONE
    # horizontal plane, including tall ones such as the whole region above the
    # topmost platform row.
    occupied = sorted((p.rect.top, p.rect.bottom) for p in platforms)
    merged: list[list[int]] = []
    for top, bottom in occupied:
        if merged and top <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], bottom)
        else:
            merged.append([top, bottom])
    planes: list[tuple[int, int]] = []
    prev_end = 0
    for top, bottom in merged:
        if top > prev_end:
            planes.append((prev_end, top))
        prev_end = max(prev_end, bottom)
    if prev_end < config.SCREEN_HEIGHT:
        planes.append((prev_end, config.SCREEN_HEIGHT))

    def plane_of(y: float) -> int:
        for i, (start, end) in enumerate(planes):
            if start <= y < end:
                return i
        return -1

    keep_clear = pygame.Rect(player_spawn[0] - 48, 0, 128, config.SCREEN_HEIGHT)
    clouds: list[Cloud] = []
    attempts = 0
    while len(clouds) < count and attempts < 2000:
        attempts += 1
        x = random.uniform(0, config.SCREEN_WIDTH - Cloud.WIDTH)
        # Quantise y to whole pixels so the checked band and the cloud's actual
        # position can never drift apart by sub-pixel amounts.
        y = float(round(random.uniform(config.TILE_SIZE, config.SCREEN_HEIGHT - 2 * config.TILE_SIZE)))
        band_top = y - margin
        band_bottom = y + Cloud.HEIGHT + margin
        # No spawning at the bottom of the screen: stay one plane above ground.
        if band_bottom > lowest_top - config.TILE_SIZE:
            continue
        # Full-width sweep must not share a horizontal plane with any platform.
        if any(p.rect.top < band_bottom and p.rect.bottom > band_top for p in platforms):
            continue
        rect = pygame.Rect(int(x), int(y), Cloud.WIDTH, Cloud.HEIGHT)
        if keep_clear.colliderect(rect):
            continue
        # Anti-bunching: at most CLOUD_MAX_PER_PLANE clouds per horizontal
        # plane. Each open vertical band counts as ONE plane regardless of its
        # height — including the tall band above the topmost platform row.
        idx = plane_of(y)
        if idx < 0:
            continue
        if sum(1 for c in clouds if plane_of(c.y) == idx) >= config.CLOUD_MAX_PER_PLANE:
            continue
        # Keep clouds from stacking on top of each other.
        if any(abs(c.x - x) < Cloud.WIDTH and abs(c.y - y) < Cloud.HEIGHT for c in clouds):
            continue
        clouds.append(Cloud(x, y, assets, speed_range))
    return clouds