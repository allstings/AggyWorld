"""The gameplay scene: level + hero + clouds/rain + hearts/damage/restart.

Encapsulated as a class (Stage 3) so the full game loop — including damage,
the invulnerability window and death → restart — can be simulated headlessly
and later handed to the Stage 5 state manager.
"""
from __future__ import annotations

import pygame

from . import config
from .clouds import RainSystem, spawn_clouds
from .hud import draw_hearts
from .level import Level
from .player import Player


class Playground:
    def __init__(self, assets):
        self.assets = assets
        self.new_field()

    # ------------------------------------------------------------- lifecycle ---
    def new_field(self) -> None:
        """(Re)start the level: fresh bricks/clouds/rain, full hearts."""
        self.level = Level(self.assets.brick_variants, self.assets.brick_variants_margins)
        self.player = Player(self.assets, self.level.spawn_point)
        self.clouds = spawn_clouds(config.CLOUD_COUNT, self.assets,
                                   self.level.platforms, self.level.spawn_point)
        self.rain = RainSystem()
        self.hearts = config.START_HEARTS
        self.invuln_timer = 0.0
        self.fail_timer: float | None = None   # not None while 'Level Failed' shows

    @property
    def failed(self) -> bool:
        return self.fail_timer is not None

    # --------------------------------------------------------------- updates ---
    def request_jump(self) -> None:
        if not self.failed:
            self.player.jump()

    def _hitbox(self) -> pygame.Rect:
        """Slightly shrunk player rect so near-misses don't feel unfair."""
        return pygame.Rect(self.player.rect.x + 6, self.player.rect.y + 6,
                           self.player.rect.width - 12, self.player.rect.height - 12)

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        # 'Level Failed' freeze + countdown, then full restart.
        if self.failed:
            self.fail_timer -= dt
            if self.fail_timer <= 0:
                self.new_field()
            return

        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)

        self.player.update(dt, keys, self.level.platforms)
        for cloud in self.clouds:
            cloud.update(dt, self.rain)
        self.rain.update(dt, self.level.platforms)

        # Rain damage — only when the invulnerability window has expired.
        if self.invuln_timer <= 0 and self._rain_contact():
            self.hearts -= 1
            self.invuln_timer = config.INVULNERABLE_TIME
            if self.hearts <= 0:
                self.fail_timer = config.FAIL_SCREEN_DURATION

    def _rain_contact(self) -> bool:
        box = self._hitbox()
        return any(box.collidepoint((int(d[0]), int(d[1]))) for d in self.rain.drops)

    # -------------------------------------------------------------- rendering ---
    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(config.level_background(0))
        self.level.draw(screen, self.assets.brick_variants)
        self.rain.draw(screen, self.assets.drop)

        # Hero flickers while invulnerable (mercy window after a rain hit).
        blinking = self.invuln_timer > 0 and int(self.invuln_timer * 10) % 2 == 0
        if not blinking:
            self.player.draw(screen)

        for cloud in self.clouds:
            cloud.draw(screen)

        draw_hearts(screen, self.assets, max(0, self.hearts))

        if self.failed:
            self._draw_fail_message(screen)

    def _draw_fail_message(self, screen: pygame.Surface) -> None:
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))
        font_big = pygame.font.Font(None, 56)
        font_small = pygame.font.Font(None, 28)
        msg = font_big.render("Level Failed!", True, (255, 90, 90))
        sub = font_small.render("Restarting level...", True, (230, 230, 230))
        cx = config.SCREEN_WIDTH // 2
        cy = config.SCREEN_HEIGHT // 2
        screen.blit(msg, msg.get_rect(center=(cx, cy - 20)))
        screen.blit(sub, sub.get_rect(center=(cx, cy + 24)))