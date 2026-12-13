"""Optional sound-effect hooks (Stage 6, TASKS.md).

The game runs completely silently until audio files are supplied: drop any of
these names into `assets/sounds/` as `.ogg` and they play automatically —
no code changes needed. Every failure path (missing mixer, corrupt file) is
swallowed so audio can never crash gameplay.

Expected filenames (all optional):
  pickup.ogg   rainbow collected
  sun.ogg      sun super-power-up collected
  hit.ogg      player damaged by rain
"""
from __future__ import annotations

import os

import pygame

SOUND_DIR = os.path.join("assets", "sounds")
HOOK_NAMES = ("pickup", "sun", "hit")


class Sfx:
    """Best-effort sound bank; a no-op when files or the mixer are absent."""

    def __init__(self) -> None:
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error:
            return                      # no audio device — stay silent
        for name in HOOK_NAMES:
            path = os.path.join(SOUND_DIR, f"{name}.ogg")
            if os.path.isfile(path):
                try:
                    self.sounds[name] = pygame.mixer.Sound(path)
                except pygame.error:
                    pass                # unreadable file — skip just this one

    def play(self, name: str) -> None:
        sound = self.sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except pygame.error:
                pass