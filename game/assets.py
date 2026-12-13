"""Asset loading for AggyWorld (PLANNING.md > Visuals).

- Individual sprites are 32x32 px files in `assets/sprites/`.
- Animation sheets are horizontal (frames sliced left->right at TILE_SIZE):
    * starrun.png     96x32 -> hero run, 3 frames
    * starjump.png    64x32 -> hero jump, 2 frames
    * cloudsheet.png  96x32 -> cloud enemy animation, 3 frames
    * bricksheet.png  96x32 -> brick variants, 3 frames

Missing assets are replaced by generated placeholders so the game can run
before every final art file arrives.
"""
from __future__ import annotations

import os

import pygame

from . import config


class AssetError(Exception):
    """Raised when a required asset cannot be loaded."""


def _asset_path(filename: str) -> str:
    return os.path.join(config.ASSET_DIR, filename)


def load_image(filename: str) -> pygame.Surface:
    """Load an image with per-pixel alpha; raise AssetError if missing/bad."""
    path = _asset_path(filename)
    try:
        surface = pygame.image.load(path).convert_alpha()
    except (pygame.error, OSError) as exc:
        raise AssetError(f"Failed to load asset '{path}': {exc}") from exc
    return surface


def slice_horizontal_sheet(sheet: pygame.Surface, frame_size: int = config.TILE_SIZE) -> list[pygame.Surface]:
    """Slice a horizontal sprite sheet into equal square frames."""
    width, height = sheet.get_size()
    if height != frame_size or width % frame_size != 0:
        raise AssetError(
            f"Expected a {frame_size}px-tall horizontal sheet with whole "
            f"{frame_size}px frames, got {width}x{height}"
        )
    return [sheet.subsurface((i * frame_size, 0, frame_size, frame_size)).copy()
            for i in range(width // frame_size)]


# ----------------------------------------------------------- placeholders ---

def _placeholder_heart() -> pygame.Surface:
    """32x32 red heart placeholder (final art not yet supplied)."""
    surf = pygame.Surface((config.TILE_SIZE, config.TILE_SIZE), pygame.SRCALPHA)
    red = (220, 40, 60, 255)
    pygame.draw.circle(surf, red, (10, 12), 7)
    pygame.draw.circle(surf, red, (22, 12), 7)
    pygame.draw.polygon(surf, red, [(3.5, 15), (28.5, 15), (16, 29)])
    return surf


def _placeholder_drop() -> pygame.Surface:
    """Small blue raindrop placeholder for rain particles."""
    surf = pygame.Surface((config.TILE_SIZE, config.TILE_SIZE), pygame.SRCALPHA)
    blue = (90, 160, 255, 230)
    pygame.draw.ellipse(surf, blue, pygame.Rect(13, 8, 7, 18))
    return surf


def content_margins(surface: pygame.Surface) -> tuple[int, int]:
    """Return (top, bottom) counts of fully transparent pixel rows.

    Used to align sprites visually: art may contain empty padding inside its
    32x32 frame (e.g. bricks occupying only the middle band), so drawing code
    shifts frames by these margins to make content meet collision surfaces.
    Margins are re-measured on every load, so improved sprite files need no
    code changes.
    """
    w, h = surface.get_size()

    def row_has_content(y: int) -> bool:
        for x in range(w):
            if surface.get_at((x, y)).a > 0:
                return True
        return False

    top = 0
    while top < h and not row_has_content(top):
        top += 1
    bottom = 0
    while bottom < h and not row_has_content(h - 1 - bottom):
        bottom += 1
    return top, bottom


def frame_margins(frames: list[pygame.Surface]) -> list[tuple[int, int]]:
    """Return [(top, bottom) transparent-margin] pairs parallel to `frames`."""
    return [content_margins(surf) for surf in frames]


# ------------------------------------------------------------ asset bundle ---

class Assets:
    """All game art in one place; falls back to placeholders when missing."""

    def __init__(self) -> None:
        self.inventory: list[str] = []      # console report of what loaded
        self.missing: list[str] = []        # assets replaced by placeholders

        # Individual 32x32 sprites.
        self.rainbow = self._load_single("rainbow.png", "rainbow")
        self.sun = self._load_single("sun.png", "sun")
        self.heart = self._load_single_optional("heart.png", _placeholder_heart, "heart")

        # Horizontal animation sheets (frames sliced left->right). Margin
        # lists run parallel to each frame list for visual alignment.
        self.hero_run = self._load_sheet("starrun.png", expected_frames=3)
        self.hero_jump = self._load_sheet("starjump.png", expected_frames=2)
        self.cloud_anim = self._load_sheet("cloudsheet.png", expected_frames=3)
        self.brick_variants = self._load_sheet("bricksheet.png", expected_frames=3)
        self.hero_run_margins = frame_margins(self.hero_run)
        self.hero_jump_margins = frame_margins(self.hero_jump)
        self.cloud_anim_margins = frame_margins(self.cloud_anim)
        self.brick_variants_margins = frame_margins(self.brick_variants)

        # Rain droplets: optional file, placeholder fallback.
        self.drop = self._load_single_optional("drop.png", _placeholder_drop, "rain drop")

        # Start-screen title page (user-supplied full 608x800 art). Optional:
        # the start screen falls back to a text-only title if missing.
        self.title: pygame.Surface | None = None
        try:
            self.title = load_image("title.png")
            self._note("title", True, f"{self.title.get_width()}x{self.title.get_height()}")
        except AssetError:
            self._note("title", False, "text-only start screen fallback")

    # -- helpers ----------------------------------------------------------
    def _note(self, name: str, ok: bool, detail: str) -> None:
        line = f"  {name:<14} {'OK ' if ok else 'PLACEHOLDER'} ({detail})"
        self.inventory.append(line)
        if not ok:
            self.missing.append(name)

    def _load_single(self, filename: str, name: str) -> pygame.Surface:
        surf = load_image(filename)  # required asset: raises on failure
        self._note(name, True, f"{surf.get_width()}x{surf.get_height()}")
        return surf

    def _load_single_optional(self, filename: str, maker, name: str) -> pygame.Surface:
        try:
            surf = load_image(filename)
            self._note(name, True, f"{surf.get_width()}x{surf.get_height()}")
            return surf
        except AssetError:
            self._note(name, False, "generated placeholder")
            return maker()

    def _load_sheet(self, filename: str, expected_frames: int) -> list[pygame.Surface]:
        sheet = load_image(filename)  # required asset: raises on failure
        frames = slice_horizontal_sheet(sheet)
        if len(frames) != expected_frames:
            raise AssetError(
                f"{filename}: expected {expected_frames} frames of "
                f"{config.TILE_SIZE}px, got {len(frames)}"
            )
        self._note(filename.split('.')[0], True, f"{len(frames)} frame(s) @ {config.TILE_SIZE}px")
        return frames

    # -- reporting ----------------------------------------------------------
    def report(self) -> str:
        lines = ["Asset inventory:"] + self.inventory
        if self.missing:
            lines.append(f"  NOTE: placeholder used for: {', '.join(self.missing)}")
        return "\n".join(lines)


def load_assets() -> Assets:
    """Load all assets and print the inventory to the console."""
    assets = Assets()
    print(assets.report())
    return assets