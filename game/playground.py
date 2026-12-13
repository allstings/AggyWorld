"""The gameplay scene: level + hero + clouds/rain + hearts/damage/restart.

Encapsulated as a class (Stage 3) so the full game loop — including damage,
the invulnerability window and death → restart — can be simulated headlessly
and later handed to the Stage 5 state manager. Stage 4 adds the scoring loop:
rainbow pickups (+1000 each), the sun super-power-up (clears all clouds, one
rainbow per platform for 15 s) and the escalating level-complete trigger
(15000 pts on level 1, +15000 per subsequent level).
"""
from __future__ import annotations

import math

import pygame

from . import config
from .clouds import RainSystem, spawn_clouds
from .hud import ScorePopups, draw_bonus_timer, draw_hearts, draw_lives, draw_score
from .level import Level
from .player import Player
from .powerups import PowerUpSystem
from .sfx import get_sfx


class Playground:
    def __init__(self, assets):
        self.assets = assets
        self.sfx = get_sfx()        # shared sound bank; silent when no files
        self.level_index = 0        # advanced by the Stage 5 state manager
        self.score = 0              # cumulative for the whole run (see new_field)
        # Lives per RUN (Refinement stage): a Playground is recreated fresh from
        # the start screen, so lives reset there — but survive level changes and
        # death restarts within the run. All hearts lost => one life gone; all
        # three lives gone flags `game_over` for the state manager.
        self.lives = config.START_LIVES
        self._game_over = False
        self.new_field()

    # ------------------------------------------------------------- lifecycle ---
    def new_field(self) -> None:
        """(Re)start the current level: fresh bricks/clouds/rain, full hearts.

        The platform layout is chosen by `level_index` (cycled through the
        defined layouts); death restarts re-use the SAME index, while the
        completion flow advances it before calling this again.
        """
        layout = Level.LAYOUTS[self.level_index % len(Level.LAYOUTS)]
        self.level = Level(self.assets.brick_variants, self.assets.brick_variants_margins,
                           layout=layout)
        self.player = Player(self.assets, self.level.spawn_point)
        # Difficulty ramp (Stage 6): more and faster clouds on later levels.
        self.clouds = spawn_clouds(config.cloud_count_for(self.level_index),
                                   self.assets, self.level.platforms,
                                   self.level.spawn_point,
                                   speed_range=config.cloud_speed_range_for(self.level_index))
        self.rain = RainSystem()
        self.hearts = config.START_HEARTS
        self.invuln_timer = 0.0
        self.fail_timer: float | None = None   # not None while 'Level Failed' shows
        # Score is CUMULATIVE for the whole run (user decision): it is never
        # reset between levels or on death restart. Level targets are absolute
        # thresholds — level n completes at 15000 x n points total, so level 2
        # starts with the 15000 already earned, and finishing level 5 means a
        # final score of 75000. Only a fresh run (new Playground from the start
        # screen) begins back at 0.
        self.complete_timer: float | None = None  # not None while 'Level Complete' shows
        self.powerups = PowerUpSystem()
        self.popups = ScorePopups()
        self._countdown_sec: int | None = None   # last second that ticked (sound hook)
        self.sfx.stop_tick()                     # cut any blip still ringing

    @property
    def failed(self) -> bool:
        return self.fail_timer is not None

    @property
    def completed(self) -> bool:
        return self.complete_timer is not None

    @property
    def game_over(self) -> bool:
        """True once all lives are exhausted (state manager shows Game Over)."""
        return self._game_over

    # --------------------------------------------------------------- updates ---
    def request_jump(self) -> None:
        if not self.failed and not self.completed:
            # `jump()` only fires when grounded — the sound follows a real jump.
            if self.player.jump():
                self.sfx.play("jump")

    def _hitbox(self) -> pygame.Rect:
        """Slightly shrunk player rect so near-misses don't feel unfair."""
        return pygame.Rect(self.player.rect.x + 6, self.player.rect.y + 6,
                           self.player.rect.width - 12, self.player.rect.height - 12)

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        # Final death: stay frozen — the state manager transitions to the
        # Game Over screen (no level restart when lives are exhausted).
        if self._game_over:
            return

        # 'Level Failed' freeze + countdown, then full restart.
        if self.failed:
            self.fail_timer -= dt
            if self.fail_timer <= 0:
                self.new_field()
            return

        # 'Level Complete' freeze + countdown, then advance to the next level
        # (new layout via level_index, new rotating background color; hearts
        # reset per level, score carries over cumulatively). Layouts/backgrounds
        # cycle endlessly — see PLANNING.md's end-of-levels note.
        if self.completed:
            self.complete_timer -= dt
            if self.complete_timer <= 0:
                self.level_index += 1
                self.new_field()
                # New level -> swap the looping background tune (a/b alternates
                # by level; mid-level death restarts deliberately keep playing).
                self.sfx.play_level_tune(self.level_index)
            return

        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)

        self.player.update(dt, keys, self.level.platforms)
        for cloud in self.clouds:
            cloud.update(dt, self.rain)
        self.rain.update(dt, self.level.platforms)

        sun_before = self.powerups.sun_active
        self.powerups.update(dt, self.level.platforms)
        self._update_countdown_tick()
        if sun_before and not self.powerups.sun_active:
            # Sun bonus elapsed: the cloud enemies RETURN to the playfield —
            # a fresh plane-safe set so the field is dangerous again.
            self.clouds = spawn_clouds(config.cloud_count_for(self.level_index),
                                       self.assets, self.level.platforms,
                                       self.level.spawn_point,
                                       speed_range=config.cloud_speed_range_for(self.level_index))
        self.popups.update(dt)

        # Pickups: rainbows score; the sun clears all clouds and starts bonus.
        for kind in self.powerups.collect(self.player.rect):
            px, py = self.player.rect.midtop
            if kind == "sun":
                self.clouds = []               # every cloud enemy vanishes...
                self.rain.drops.clear()        # ...and their rain with them
                self.powerups.start_bonus(self.level.platforms)
                self.popups.add("SUN POWER!", px - 40, py - 24, (255, 215, 80))
                self.sfx.play("sun")
            else:
                self.score += config.RAINBOW_POINTS
                self.popups.add(f"+{config.RAINBOW_POINTS}", px, py - 24)
                self.sfx.play("pickup")

        # Level completion fires once at this level's target score.
        if (self.score >= config.level_target_score(self.level_index)
                and not self.completed and not self.failed):
            self.complete_timer = config.LEVEL_COMPLETE_DURATION

        # Rain damage — only when the invulnerability window has expired.
        if self.invuln_timer <= 0 and self._rain_contact():
            self.hearts -= 1
            self.invuln_timer = config.INVULNERABLE_TIME
            self.sfx.play("hit")
            if self.hearts <= 0:
                # Out of hearts: lose one life (Refinement). If that was the
                # last life, flag game over instead of restarting the level.
                self.lives -= 1
                if self.lives <= 0:
                    self._game_over = True
                self.fail_timer = config.FAIL_SCREEN_DURATION

    def _update_countdown_tick(self) -> None:
        """One `powerup_countdown.ogg` blip per elapsed second of the sun bonus.

        Fires whenever the displayed whole-second changes while the power-up is
        active, and cuts the (possibly longer-than-1 s) clip when the countdown
        stops. Other effects play on separate mixer channels concurrently.
        """
        if self.powerups.sun_active:
            second = math.ceil(self.powerups.bonus_timer or 0.0)
            if second != self._countdown_sec:
                self._countdown_sec = second
                self.sfx.play_tick()
        elif self._countdown_sec is not None:
            self._countdown_sec = None
            self.sfx.stop_tick()

    def _rain_contact(self) -> bool:
        box = self._hitbox()
        return any(box.collidepoint((int(d[0]), int(d[1]))) for d in self.rain.drops)

    # -------------------------------------------------------------- rendering ---
    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(config.level_background(self.level_index))
        self.level.draw(screen, self.assets.brick_variants)
        self.powerups.draw(screen, self.assets)
        self.rain.draw(screen, self.assets.drop)

        # Hero flickers while invulnerable (mercy window after a rain hit).
        blinking = self.invuln_timer > 0 and int(self.invuln_timer * 10) % 2 == 0
        if not blinking:
            self.player.draw(screen)

        for cloud in self.clouds:
            cloud.draw(screen)

        draw_hearts(screen, self.assets, max(0, self.hearts))
        draw_lives(screen, self.lives)
        draw_score(screen, self.score, config.level_target_score(self.level_index))
        self.popups.draw(screen)
        if self.powerups.sun_active:
            remaining = max(0.0, self.powerups.bonus_timer or 0.0)
            draw_bonus_timer(screen, remaining)

        if self.failed:
            self._draw_fail_message(screen)
        elif self.completed:
            self._draw_complete_message(screen)

    def _draw_complete_message(self, screen: pygame.Surface) -> None:
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))
        font_big = pygame.font.Font(None, 56)
        font_small = pygame.font.Font(None, 28)
        msg = font_big.render("Level Complete!", True, (140, 255, 140))
        sub = font_small.render(f"Score: {self.score}", True, (230, 230, 230))
        cx = config.SCREEN_WIDTH // 2
        cy = config.SCREEN_HEIGHT // 2
        screen.blit(msg, msg.get_rect(center=(cx, cy - 20)))
        screen.blit(sub, sub.get_rect(center=(cx, cy + 24)))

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