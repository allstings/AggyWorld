"""Game states: START (title page) → PLAYING → GAME_OVER (Refinement stage).

The start screen shows the user-supplied full-page `title.png` art with a
pulsing "Press ENTER/SPACE to play" prompt on the left side about two thirds
of the way down. If the title art is missing, a text-only fallback renders on
the level background color instead. PLAYING delegates everything to Playground;
level progression (layout + rotating background per level) lives there too.

GAME_OVER appears when all three lives are exhausted: the frozen final field
is dimmed behind a menu offering "Start Over" (back to the opening screen with
a fresh run) or "Quit Game". The all-time high score is loaded from and saved
to `highscore.md` via game.highscore whenever it is beaten.

PAUSED intercepts ESC during play: the level freezes dimmed behind a quit
confirmation ("Yes, Quit" / "No, Continue") so an accidental key press can't
destroy a run — the level tune keeps playing while paused.
"""
from __future__ import annotations

import math

import pygame

from .. import config, highscore
from ..playground import Playground
from ..sfx import get_sfx

START = "START"
PLAYING = "PLAYING"
GAME_OVER = "GAME_OVER"
PAUSED = "PAUSED"

# Quit-confirmation menu options shown when ESC is pressed during play.
QUIT_OPTIONS = ("Yes, Quit", "No, Continue")


class GameManager:
    """Top-level state machine owned by the main loop (testable headlessly)."""

    def __init__(self, assets):
        self.assets = assets
        self.state = START
        self.sfx = get_sfx()                # shared bank: theme + UI sounds
        self.playground = Playground(assets)
        self.time = 0.0                      # drives the prompt pulse
        font = pygame.font.Font(None, 34)
        self._prompt = font.render("Press ENTER/SPACE to play", True, (255, 255, 255))
        # All-time high score persistence (Refinement stage).
        self.high_score = highscore.load_high_score()
        # Game Over menu: 0 = Start Over, 1 = Quit Game.
        self.game_over_choice = 0
        # Pause quit-confirmation menu (QUIT_OPTIONS); defaults to the safe
        # "No, Continue" so an accidental ENTER cannot end a run.
        self.quit_choice = 1
        # Opening-screen theme loops until the game starts or quits
        # (Sound Enhancements round); resumes whenever we return to title.
        self.sfx.play_theme()

    # --------------------------------------------------------------- input ---
    def handle_key(self, key: int) -> bool:
        """Handle a KEYDOWN; returns True when the game should quit."""
        if key == pygame.K_ESCAPE:
            if self.state == PLAYING:
                # ESC during play asks for confirmation instead of quitting.
                self.quit_choice = 1                  # default: No, Continue
                self.state = PAUSED
                return False
            if self.state == PAUSED:
                self.state = PLAYING                  # ESC backs out (continue)
                return False
            self.sfx.stop_music()          # quiet the music channel on quit
            return True
        if self.state == START and key in (pygame.K_RETURN, pygame.K_SPACE):
            self.start_play()
        elif self.state == GAME_OVER:
            quit_game = self._handle_game_over_key(key)
            if quit_game:
                return True
        elif self.state == PAUSED:
            quit_game = self._handle_pause_key(key)
            if quit_game:
                return True
        return False

    def _handle_game_over_key(self, key: int) -> bool:
        """Menu navigation on the Game Over screen; True => quit the game."""
        if key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            self.game_over_choice = 1 - self.game_over_choice
            return False
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.sfx.play("menu_click")    # confirms either option
            if self.game_over_choice == 0:      # Start Over -> opening screen
                self.state = START
                self.sfx.play_theme()          # title music resumes
            else:                               # Quit Game
                self.sfx.stop_music()
                return True
        return False

    def _handle_pause_key(self, key: int) -> bool:
        """Quit-confirmation navigation while paused; True => quit the game."""
        if key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            self.quit_choice = 1 - self.quit_choice
            return False
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.quit_choice == 0:      # Yes, Quit -> terminate the game
                self.sfx.stop_music()
                return True
            self.state = PLAYING           # No, Continue -> back to the level
        return False

    def start_play(self) -> None:
        """ENTER/SPACE on the title page begins a fresh run from level 1."""
        self.sfx.play("menu_click")        # Start selected on the title screen
        self.sfx.stop_music()              # theme ends when the game starts
        self.playground = Playground(self.assets)   # clean slate every run
        self.game_over_choice = 0
        self.state = PLAYING
        # Per-level background tune (a/b alternation): level 1 -> tune_level_a.
        self.sfx.play_level_tune(self.playground.level_index)

    # ------------------------------------------------------------- updates ---
    def update(self, dt: float, keys: pygame.key.ScancodeWrapper) -> None:
        self.time += dt
        if self.state == PLAYING:
            pg = self.playground
            pg.update(dt, keys)
            # Track the all-time high score; persist immediately whenever it
            # is beaten so even an ESC-quit mid-run keeps the new best.
            if pg.score > self.high_score:
                self.high_score = pg.score
                highscore.save_high_score(self.high_score)
            # All lives exhausted -> Game Over screen (frozen final field)
            # with the game-over sting; level music stops with the run.
            if pg.game_over:
                self.sfx.stop_music()
                self.sfx.play("game_over")
                self.game_over_choice = 0
                self.state = GAME_OVER

    # ----------------------------------------------------------- rendering ---
    def draw(self, screen: pygame.Surface) -> None:
        if self.state == START:
            self._draw_start(screen)
        elif self.state == PLAYING:
            self.playground.draw(screen)
        elif self.state == PAUSED:
            self._draw_pause(screen)
        else:
            self._draw_game_over(screen)

    def _draw_start(self, screen: pygame.Surface) -> None:
        if self.assets.title is not None:
            title = self.assets.title
            if title.get_size() != (config.SCREEN_WIDTH, config.SCREEN_HEIGHT):
                title = pygame.transform.scale(
                    title, (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
            screen.blit(title, (0, 0))
        else:
            # Text-only fallback when title.png is missing.
            screen.fill(config.level_background(0))
            font_big = pygame.font.Font(None, 72)
            msg = font_big.render("AggyWorld", True, (255, 255, 255))
            screen.blit(msg, msg.get_rect(center=(config.SCREEN_WIDTH // 2,
                                                  config.SCREEN_HEIGHT // 3)))

        # Pulsing prompt: left side, ~two thirds of the way down (nudged
        # 20 px UP from that base position per user request).
        self._prompt.set_alpha(int(160 + 95 * math.sin(self.time * 4.0)))
        screen.blit(self._prompt,
                    self._prompt.get_rect(midleft=(32, int(config.SCREEN_HEIGHT * 2 / 3) - 20)))

    def _draw_pause(self, screen: pygame.Surface) -> None:
        # Frozen level dimmed behind the quit confirmation; music keeps playing.
        self.playground.draw(screen)
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        font_big = pygame.font.Font(None, 48)
        font_mid = pygame.font.Font(None, 32)
        cx = config.SCREEN_WIDTH // 2
        cy = config.SCREEN_HEIGHT // 2

        title = font_big.render("Quit Game?", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(cx, cy - 90)))
        sub = font_mid.render("Do you really wish to quit?",
                              True, (210, 210, 210))
        screen.blit(sub, sub.get_rect(center=(cx, cy - 48)))

        for i, label in enumerate(QUIT_OPTIONS):
            selected = (i == self.quit_choice)
            color = (255, 255, 255) if selected else (170, 170, 170)
            surf = font_mid.render(label, True, color)
            rect = surf.get_rect(center=(cx, cy + 20 + i * 46))
            screen.blit(surf, rect)
            if selected:   # arrow marker beside the highlighted option
                arrow = font_mid.render(">", True, (255, 215, 80))
                screen.blit(arrow, arrow.get_rect(midright=(rect.left - 12, rect.centery)))

        hint = pygame.font.Font(None, 24).render("UP/DOWN to choose — ENTER to confirm",
                                                 True, (190, 190, 190))
        screen.blit(hint, hint.get_rect(midbottom=(cx, config.SCREEN_HEIGHT - 16)))

    def _draw_game_over(self, screen: pygame.Surface) -> None:
        # Frozen final field dimmed behind the menu.
        self.playground.draw(screen)
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))

        font_big = pygame.font.Font(None, 64)
        font_mid = pygame.font.Font(None, 32)
        cx = config.SCREEN_WIDTH // 2
        cy = config.SCREEN_HEIGHT // 2

        title = font_big.render("GAME OVER", True, (255, 90, 90))
        screen.blit(title, title.get_rect(center=(cx, cy - 130)))

        score_line = font_mid.render(f"Final Score: {self.playground.score}",
                                     True, (230, 230, 230))
        screen.blit(score_line, score_line.get_rect(center=(cx, cy - 70)))

        high_line = font_mid.render(f"High Score: {self.high_score}",
                                    True, (255, 215, 80))
        screen.blit(high_line, high_line.get_rect(center=(cx, cy - 34)))

        options = ("Start Over", "Quit Game")
        for i, label in enumerate(options):
            selected = (i == self.game_over_choice)
            color = (255, 255, 255) if selected else (170, 170, 170)
            surf = font_mid.render(label, True, color)
            rect = surf.get_rect(center=(cx, cy + 40 + i * 46))
            screen.blit(surf, rect)
            if selected:   # arrow marker beside the highlighted option
                arrow = font_mid.render(">", True, (255, 215, 80))
                screen.blit(arrow, arrow.get_rect(midright=(rect.left - 12, rect.centery)))

        hint = pygame.font.Font(None, 24).render("UP/DOWN to choose — ENTER to confirm",
                                                 True, (190, 190, 190))
        screen.blit(hint, hint.get_rect(midbottom=(cx, config.SCREEN_HEIGHT - 16)))