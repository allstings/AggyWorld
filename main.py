"""AggyWorld — entry point.

Stage 0 (see TASKS.md): opens the 608x800 vertical window, renders every
loaded sprite as a debug grid with an FPS counter, and quits on ESC.
Later stages replace this with the start screen / gameplay states.
"""
import sys

import pygame

from game import config
from game.assets import AssetError, load_assets


def draw_debug_screen(screen: pygame.Surface, clock: pygame.time.Clock, assets) -> None:
    """Render all sprites in a labeled grid + FPS counter."""
    screen.fill(config.level_background(0))

    title = pygame.font.Font(None, 42).render("AggyWorld — Stage 0 Asset Check", True, (255, 255, 255))
    screen.blit(title, title.get_rect(midtop=(config.SCREEN_WIDTH // 2, 16)))

    groups = [
        ("Hero: run", assets.hero_run),
        ("Hero: jump", assets.hero_jump),
        ("Cloud enemy", assets.cloud_anim),
        ("Bricks", assets.brick_variants),
        ("Power-ups & HUD", [assets.rainbow, assets.sun, assets.heart]),
        ("Rain drop", [assets.drop]),
    ]

    label_font = pygame.font.Font(None, 24)
    y = 90
    for label, surfaces in groups:
        text = label_font.render(label, True, (230, 230, 230))
        screen.blit(text, (16, y))
        x = 16
        row_y = y + 28
        for i, surf in enumerate(surfaces):
            frame_box = pygame.Rect(x, row_y, config.TILE_SIZE, config.TILE_SIZE)
            pygame.draw.rect(screen, (90, 90, 90), frame_box.inflate(4, 4), 1)
            screen.blit(surf, frame_box)
            x += config.TILE_SIZE + 8
        y = row_y + config.TILE_SIZE + 26

    fps_text = label_font.render(f"FPS: {clock.get_fps():.0f}", True, (180, 255, 180))
    screen.blit(fps_text, (config.SCREEN_WIDTH - fps_text.get_width() - 12, config.SCREEN_HEIGHT - 30))

    esc_text = label_font.render("Press ESC to quit", True, (200, 200, 200))
    screen.blit(esc_text, esc_text.get_rect(midbottom=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT - 8)))


def main() -> int:
    pygame.init()
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption(config.WINDOW_TITLE)
    clock = pygame.time.Clock()

    try:
        assets = load_assets()
    except AssetError as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        return 1

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        draw_debug_screen(screen, clock, assets)
        pygame.display.flip()
        clock.tick(config.FPS)

    pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())