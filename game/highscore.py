"""All-time high score persistence (Refinement stage of TASKS.md).

The best-ever score lives in `highscore.md` at the project root (the game
directory). The file is created on first write if missing; a missing or
malformed file simply reads back as 0, so persistence never crashes the game.
"""
from __future__ import annotations

from . import config

_MARKER = "**Best Score:**"


def load_high_score() -> int:
    """Return the stored high score (0 when the file is missing/unreadable)."""
    try:
        with open(config.HIGH_SCORE_PATH, "r", encoding="utf-8") as fh:
            for line in fh:
                stripped = line.strip()
                if stripped.startswith(_MARKER):
                    # Everything after the marker is the score (the marker
                    # itself contains a colon, so don't split on ':').
                    return max(0, int(stripped[len(_MARKER):].strip()))
    except (OSError, ValueError):
        pass
    return 0


def save_high_score(score: int) -> None:
    """Write the high score to `highscore.md`, creating/overwriting it."""
    with open(config.HIGH_SCORE_PATH, "w", encoding="utf-8") as fh:
        fh.write("# AggyWorld High Score\n\n"
                 f"{_MARKER} {int(score)}\n")