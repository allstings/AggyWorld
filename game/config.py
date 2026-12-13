"""AggyWorld configuration constants.

Single source of truth for gameplay/display settings (see PLANNING.md).

Also resolves resource locations for both development and PyInstaller-frozen
builds: bundled read-only assets come from the bundle root (`sys._MEIPASS`),
while writable user files (the high score) live next to the executable.
"""
import os
import sys

# ---------------------------------------------------------------- display ---
TILE_SIZE = 32                      # every sprite is 32x32 px
SCREEN_WIDTH = 608                 # 19 tiles wide (vertical orientation)
SCREEN_HEIGHT = 800                # 25 tiles tall
FPS = 60
WINDOW_TITLE = "AggyWorld"

# ---------------------------------------------------------------- scoring ---
RAINBOW_POINTS = 1000              # points per rainbow pickup
LEVEL_TARGET_BASE = 15000          # points to complete level 1; target grows by this each level (30000, 45000, ...)
START_HEARTS = 5                   # hearts at the start of every round
START_LIVES = 3                    # lives per run (Refinement): all hearts lost = one life gone

# ------------------------------------------------------------- power-ups ---
SUN_BONUS_DURATION = 15.0          # seconds: all clouds vanish, rainbow on each platform (reduced from 30 after playtest)
RAINBOW_MAX_ACTIVE = 3             # concurrent random rainbow pickups
RAINBOW_SPAWN_INTERVAL = 4.0       # seconds between spawn attempts
SUN_SPAWN_INTERVAL = 18.0          # seconds between sun spawn attempts (normal mode)
RAINBOW_TTL = 12.0                 # an uncollected random rainbow fades after this many s
SUN_TTL = 8.0                      # an uncollected sun vanishes faster than rainbows
LEVEL_COMPLETE_DURATION = 3.0      # seconds the 'Level Complete' overlay shows before restart

# ------------------------------------------------------------- gameplay ----
PLAYER_SPEED = 260                 # px/s horizontal movement
JUMP_STRENGTH = 580                # initial upward jump velocity (px/s)
GRAVITY = 1600                     # downward acceleration (px/s^2)
INVULNERABLE_TIME = 1.5            # seconds of mercy (flicker) after taking rain damage
FAIL_SCREEN_DURATION = 2.5         # seconds the 'Level Failed' message shows before restart

CLOUD_COUNT = 5                    # rain clouds patrolling the playfield
CLOUD_MIN_SPEED = 35               # px/s, slowest patrol speed (reduced 50% after playtest)
CLOUD_MAX_SPEED = 70               # px/s, fastest patrol speed (reduced 50% after playtest)
CLOUD_ANIM_FPS = 6.0               # cloud sprite animation cycle speed
CLOUD_SPAWN_MARGIN = 6             # px clearance kept around platforms when spawning
CLOUD_MAX_PER_PLANE = 2            # max enemy clouds sharing any horizontal plane (anti-bunching)
RAIN_INTERVAL = 0.12               # seconds between a cloud's droplet emissions
RAIN_FALL_SPEED = 214              # px/s downward rain velocity (± jitter; reduced a further 25% after playtest)
MAX_RAIN_DROPS = 600               # hard cap on active particles

# Difficulty ramp per level (Stage 6): more clouds and faster patrols as the
# run progresses, both capped so late levels stay playable.
DIFFICULTY_EXTRA_CLOUDS_PER_LEVEL = 1   # extra clouds added per level after the first
DIFFICULTY_MAX_EXTRA_CLOUDS = 4         # cap on those extras (5 -> max 9 clouds)
DIFFICULTY_SPEED_STEP = 0.15            # patrol-speed multiplier gain per level
DIFFICULTY_SPEED_CAP_MULT = 2.0         # hard cap on the speed multiplier

# --------------------------------------------------------------- assets ----
def _bundle_root() -> str:
    """Read-only resource root: PyInstaller bundle when frozen, else project."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS",
                       os.path.dirname(os.path.abspath(sys.executable)))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _app_root() -> str:
    """Writable app root for user files: folder holding the executable."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# `assets/` will eventually hold sounds, fonts and backgrounds too.
RESOURCE_DIR = _bundle_root()
ASSET_DIR = os.path.join(RESOURCE_DIR, "assets", "sprites")

# All-time high score persistence (Refinement stage): plain-markdown file in
# the game directory (next to the executable), created on first write if
# missing. Deliberately NOT inside the bundle so it survives restarts.
HIGH_SCORE_PATH = os.path.join(_app_root(), "highscore.md")

# Per-level rotating background colors (cycled by level index).
LEVEL_BACKGROUNDS = [
    (35, 42, 70),      # deep night blue
    (70, 35, 60),      # dusk plum
    (30, 60, 55),      # teal forest
    (65, 55, 30),      # amber twilight
    (40, 40, 80),      # indigo
]


def level_target_score(level_index: int) -> int:
    """Points needed to complete a level (0-based index; level 1 = 15000)."""
    return LEVEL_TARGET_BASE * (level_index + 1)


def cloud_count_for(level_index: int) -> int:
    """Cloud enemies for a level, ramping up and capped."""
    extra = min(DIFFICULTY_MAX_EXTRA_CLOUDS,
                level_index * DIFFICULTY_EXTRA_CLOUDS_PER_LEVEL)
    return CLOUD_COUNT + extra


def cloud_speed_range_for(level_index: int) -> tuple[float, float]:
    """Patrol speed range for a level, scaled up and capped."""
    mult = min(DIFFICULTY_SPEED_CAP_MULT,
               1.0 + level_index * DIFFICULTY_SPEED_STEP)
    return (CLOUD_MIN_SPEED * mult, CLOUD_MAX_SPEED * mult)


def level_background(level_index: int) -> tuple[int, int, int]:
    """Return the rotating background color for a 0-based level index."""
    return LEVEL_BACKGROUNDS[level_index % len(LEVEL_BACKGROUNDS)]