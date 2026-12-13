"""Hero star: movement, gravity, platform collision and animation.

Physics constants live in `game/config.py` (jump strength/distance tuning is a
later stage; Stage 1 just needs solid, jitter-free footing — see TASKS.md).
Positions are accumulated as floats for smooth motion; the pygame Rect is an
integer view refreshed each frame.
"""
from __future__ import annotations

import pygame

from . import config


class Player:
    def __init__(self, assets, spawn: tuple[int, int]):
        self.assets = assets
        self._spawn = spawn  # feet-on-ground pixel position (x, y)
        self.width = config.TILE_SIZE
        self.height = config.TILE_SIZE
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.reset()

    # ------------------------------------------------------------- state ---
    def reset(self) -> None:
        x, ground_y = self._spawn
        self.x = float(x)
        self.y = float(ground_y - self.height)   # feet resting on the ground line
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = True
        self.facing_right = True
        self.anim_time = 0.0
        self._sync_rect()

    def _sync_rect(self) -> None:
        self.rect.topleft = (int(round(self.x)), int(round(self.y)))

    def jump(self) -> bool:
        """Apply a jump impulse if grounded (called on key-down, not held).

        Returns True when the jump actually fired so callers can cue effects
        (e.g. the optional `jump.ogg` sound hook) only on real jumps.
        """
        if self.on_ground:
            self.vy = -config.JUMP_STRENGTH
            self.on_ground = False
            return True
        return False

    # ----------------------------------------------------------- physics ---
    def update(self, dt: float, keys: pygame.key.ScancodeWrapper, platforms) -> None:
        # Horizontal input.
        self.vx = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -config.PLAYER_SPEED
            self.facing_right = False
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = config.PLAYER_SPEED
            self.facing_right = True

        # Gravity.
        self.vy += config.GRAVITY * dt
        self.vy = min(self.vy, 1200)  # terminal velocity cap (anti-tunneling aid)

        # Move + resolve per axis so corners behave predictably.
        self._move_x(self.vx * dt, platforms)
        landed = self._move_y(self.vy * dt, platforms)

        # Grounded check: landing this frame OR resting within 1px of a surface.
        # The probe keeps `on_ground` stable while standing (gravity alone would
        # otherwise make it flicker every frame).
        if landed:
            self.on_ground = True
        else:
            probe = self.rect.move(0, 1)
            self.on_ground = any(probe.colliderect(p.rect) for p in platforms)

        # Screen bounds: cannot leave the playfield horizontally; if the hero
        # ever falls off the bottom (no ground), respawn at spawn point.
        self.x = max(0.0, min(self.x, config.SCREEN_WIDTH - self.width))
        if self.y > config.SCREEN_HEIGHT:
            self.reset()

        self._sync_rect()

        # Animation clock.
        if self.vx != 0 and self.on_ground:
            self.anim_time += dt * 8.0   # run cycle speed (frames/sec)
        else:
            self.anim_time = 0.0

    def _move_x(self, dx: float, platforms) -> None:
        self.x += dx
        rect = pygame.Rect(int(round(self.x)), int(round(self.y)), self.width, self.height)
        for p in platforms:
            if rect.colliderect(p.rect):
                if dx > 0:
                    self.x = float(p.rect.left - self.width)
                elif dx < 0:
                    self.x = float(p.rect.right)
                rect.topleft = (int(round(self.x)), int(round(self.y)))

    def _move_y(self, dy: float, platforms) -> bool:
        """Move vertically with collision; return True if landed on a surface."""
        self.y += dy
        rect = pygame.Rect(int(round(self.x)), int(round(self.y)), self.width, self.height)
        landed = False
        for p in platforms:
            if rect.colliderect(p.rect):
                if dy >= 0:                     # falling: land on top
                    self.y = float(p.rect.top - self.height)
                    self.vy = 0.0
                    landed = True
                else:                           # rising: bonk head
                    self.y = float(p.rect.bottom)
                    self.vy = 0.0
                rect.topleft = (int(round(self.x)), int(round(self.y)))
        return landed

    # -------------------------------------------------------- rendering ---
    def current_frame(self) -> tuple[pygame.Surface, int]:
        """Return (frame surface, bottom transparent-margin in px)."""
        if not self.on_ground:
            frames = self.assets.hero_jump          # airborne: jump sheet (2 frames)
            idx = 0 if self.vy < 0 else len(frames) - 1  # rising vs falling pose
            frame = frames[idx]
            margin = self.assets.hero_jump_margins[idx][1]
        elif self.vx != 0:
            frames = self.assets.hero_run           # running: run sheet (3 frames)
            idx = int(self.anim_time) % len(frames)
            frame = frames[idx]
            margin = self.assets.hero_run_margins[idx][1]
        else:
            idx = 1                                 # idle pose = middle run frame
            frame = self.assets.hero_run[idx]
            margin = self.assets.hero_run_margins[idx][1]
        if not self.facing_right:                  # horizontal flip keeps margins
            frame = pygame.transform.flip(frame, True, False)
        return frame, margin

    def draw(self, screen: pygame.Surface) -> None:
        frame, bottom_margin = self.current_frame()
        # Shift down by the frame's transparent bottom margin so the star's
        # visible feet meet the platform surface exactly (0 px visual gap).
        screen.blit(frame, (self.rect.x, self.rect.y + bottom_margin))