"""Aggy's World - Utility functions and constants."""

# Game constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_RED = (255, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (0, 0, 255)

# Sprite dimensions (placeholder - will be updated when sprite sheets are provided)
SPRITE_WIDTH = 32
SPRITE_HEIGHT = 48

def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a value between min_val and max_val."""
    return max(min_val, min(value, max_val))

def lerp(start: float, end: float, t: float) -> float:
    """Linear interpolation between start and end values."""
    return start + (end - start) * t
