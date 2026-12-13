"""Optional sound hooks (Stage 6 + Sound Enhancements, TASKS.md).

The game runs completely silently until audio files are supplied: drop any of
these names into `assets/sounds/` as `.ogg` and they play automatically —
no code changes needed. Every failure path (missing mixer, corrupt file) is
swallowed so audio can never crash gameplay.

Expected filenames (all optional):
  pickup.ogg       rainbow collected
  sun.ogg          sun super-power-up collected
  hit.ogg          player damaged by rain
  jump.ogg         hero jumps (only when the jump actually fires)
  menu_click.ogg   "Start" selected on the title screen; Start Over / Quit
                   Game chosen on the Game Over screen
  game_over.ogg    all lives exhausted → Game Over screen shown
  powerup_countdown.ogg
                   one blip per second during the sun power-up countdown;
                   stops when the countdown ends and plays concurrently with
                   other effects (e.g. a pickup grabbed mid-countdown)
  theme_loop.ogg   opening-screen music, looped via pygame.mixer.music until
                   the game starts or quits (resumes when returning to title)
  tune_level_a.ogg / tune_level_b.ogg
                   per-level background tunes on the same music channel,
                   alternating by level (level 1 = a, level 2 = b, …); they
                   loop from level start until the next level begins

A shared bank is handed out by `get_sfx()` so Playground and GameManager use
one instance instead of loading the files twice.
"""
from __future__ import annotations

import os

import pygame

from . import config

# Bundle-aware: resolves from the PyInstaller bundle when frozen.
SOUND_DIR = os.path.join(config.RESOURCE_DIR, "assets", "sounds")
HOOK_NAMES = ("pickup", "sun", "hit", "jump", "menu_click", "game_over",
              "powerup_countdown")
THEME_NAME = "theme_loop"
# Per-level background tunes, alternating by level parity (level 1 -> a, ...).
LEVEL_TUNES = ("tune_level_a.ogg", "tune_level_b.ogg")


class Sfx:
    """Best-effort sound bank; a no-op when files or the mixer are absent."""

    def __init__(self) -> None:
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self._tick_channel: pygame.mixer.Channel | None = None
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

    # ------------------------------------------------ countdown tick ----
    def play_tick(self) -> None:
        """Fire one `powerup_countdown.ogg` blip (once per countdown second).

        The blip is tracked on its own channel so it can be cut short when the
        countdown stops, while other effects (pickups etc.) keep using separate
        mixer channels and play concurrently with it.
        """
        sound = self.sounds.get("powerup_countdown")
        if sound is not None:
            try:
                self._tick_channel = sound.play()
            except pygame.error:
                pass

    def stop_tick(self) -> None:
        """Silence the countdown blip when the power-up timer stops."""
        channel, self._tick_channel = self._tick_channel, None
        if channel is not None:
            try:
                channel.stop()
            except pygame.error:
                pass

    # ------------------------------------------------------- music channel --
    def _loop_track(self, filename: str) -> None:
        """Load and infinitely loop one file on the shared music channel."""
        path = os.path.join(SOUND_DIR, filename)
        if not os.path.isfile(path):
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(-1)          # loop forever until stopped
        except pygame.error:
            pass

    def play_theme(self) -> None:
        """Loop `theme_loop.ogg` on the opening screen (infinite loop)."""
        self._loop_track(f"{THEME_NAME}.ogg")

    def play_level_tune(self, level_index: int) -> None:
        """Loop the background tune for a 0-based level index (a/b alternation).

        Level 1 plays `tune_level_a.ogg`, level 2 `tune_level_b.ogg`, and so on,
        cycling endlessly. The previous track is replaced automatically.
        """
        self._loop_track(LEVEL_TUNES[level_index % len(LEVEL_TUNES)])

    def stop_music(self) -> None:
        """Stop whatever loops on the music channel (theme or level tune)."""
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass


_SHARED: Sfx | None = None


def get_sfx() -> Sfx:
    """Return the shared sound bank (created on first use)."""
    global _SHARED
    if _SHARED is None:
        _SHARED = Sfx()
    return _SHARED