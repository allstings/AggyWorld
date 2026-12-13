"""Power-up pickups for AggyWorld (Stage 4, TASKS.md / PLANNING.md).

Rainbows appear randomly on platforms (+1000 points each when collected).
The sun is a rare super-power-up: collecting it clears all cloud enemies and
spawns one rainbow on EVERY platform for SUN_BONUS_DURATION seconds. While
the bonus runs the normal spawner is paused; afterwards normal spawning
resumes and any uncollected bonus rainbows are removed.

Rainbows rest exactly on top of a platform surface (reachable by jumping);
placement rejects positions overlapping other pickups or leaving the screen.
"""
from __future__ import annotations

import random

import pygame

from . import config


class Pickup:
    """A collectible sprite resting on (or near) a platform."""

    def __init__(self, kind: str, rect: pygame.Rect, ttl: float):
        self.kind = kind                        # "rainbow" or "sun"
        self.rect = rect
        self.ttl = ttl                          # seconds before it fades away


class PowerUpSystem:
    """Owns all active pickups plus the rainbow/sun spawn timers."""

    def __init__(self):
        self.pickups: list[Pickup] = []
        self.spawn_timer = config.RAINBOW_SPAWN_INTERVAL
        self.sun_timer = random.uniform(0.5 * config.SUN_SPAWN_INTERVAL,
                                        config.SUN_SPAWN_INTERVAL)
        self.bonus_timer: float | None = None   # not None while the sun bonus runs

    # ------------------------------------------------------------- queries ---
    @property
    def sun_active(self) -> bool:
        return self.bonus_timer is not None

    def count(self, kind: str) -> int:
        return sum(1 for p in self.pickups if p.kind == kind)

    # ------------------------------------------------------------ spawning ---
    @staticmethod
    def _place_on_platform(platforms, existing: list[Pickup]) -> pygame.Rect | None:
        """Resting rect on a random platform, avoiding overlaps/off-screen."""
        platform = random.choice(platforms)
        span_left = platform.rect.left + 4
        span_right = platform.rect.right - config.TILE_SIZE - 4
        if span_right < span_left:              # platform too narrow for a sprite
            return None
        top = platform.rect.top - config.TILE_SIZE   # resting on the brick surface
        for _ in range(20):
            x = random.uniform(span_left, span_right)
            rect = pygame.Rect(int(x), top, config.TILE_SIZE, config.TILE_SIZE)
            if rect.left < 0 or rect.right > config.SCREEN_WIDTH:
                continue
            if any(rect.colliderect(p.rect) for p in existing):
                continue
            return rect
        return None

    def _spawn(self, kind: str, platforms) -> None:
        existing = self.pickups
        rect = self._place_on_platform(platforms, existing)
        if rect is None:
            return
        ttl = config.SUN_TTL if kind == "sun" else config.RAINBOW_TTL
        self.pickups.append(Pickup(kind, rect, ttl))

    # ------------------------------------------------------------- updates ---
    def start_bonus(self, platforms) -> None:
        """Sun collected: replace the field with one rainbow per platform."""
        self.bonus_timer = config.SUN_BONUS_DURATION
        self.pickups.clear()
        for _ in platforms:
            rect = self._place_on_platform(platforms, self.pickups)
            if rect is not None:
                # Bonus rainbows live for the whole bonus window.
                self.pickups.append(Pickup("rainbow", rect, config.SUN_BONUS_DURATION))

    def update(self, dt: float, platforms) -> None:
        # Age and fade pickups.
        kept = []
        for p in self.pickups:
            p.ttl -= dt
            if p.ttl > 0:
                kept.append(p)
        self.pickups = kept

        if self.bonus_timer is not None:
            # Bonus mode: no normal spawning; leftover pickups clear at expiry.
            self.bonus_timer -= dt
            if self.bonus_timer <= 0:
                self.bonus_timer = None
                self.pickups.clear()            # uncollected bonus rainbows go
                self.spawn_timer = config.RAINBOW_SPAWN_INTERVAL
                self.sun_timer = random.uniform(0.5 * config.SUN_SPAWN_INTERVAL,
                                                config.SUN_SPAWN_INTERVAL)
            return

        # Normal mode: timed rainbow spawns up to the active cap...
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer += config.RAINBOW_SPAWN_INTERVAL
            if self.count("rainbow") < config.RAINBOW_MAX_ACTIVE:
                self._spawn("rainbow", platforms)
        # ...and rare sun attempts (never more than one on the field).
        self.sun_timer -= dt
        if self.sun_timer <= 0:
            self.sun_timer = random.uniform(0.75 * config.SUN_SPAWN_INTERVAL,
                                            1.5 * config.SUN_SPAWN_INTERVAL)
            if self.count("sun") == 0:
                self._spawn("sun", platforms)

    # ----------------------------------------------------------- collecting ---
    def collect(self, box: pygame.Rect) -> list[str]:
        """Remove and report every pickup type overlapping `box`."""
        collected = []
        kept = []
        for p in self.pickups:
            if box.colliderect(p.rect):
                collected.append(p.kind)
            else:
                kept.append(p)
        self.pickups = kept
        return collected

    # ----------------------------------------------------------- rendering ---
    def draw(self, screen: pygame.Surface, assets) -> None:
        for p in self.pickups:
            sprite = assets.sun if p.kind == "sun" else assets.rainbow
            screen.blit(sprite, p.rect.topleft)