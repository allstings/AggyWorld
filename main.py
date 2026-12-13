"""AggyWorld — entry point.

Stage 1 (see TASKS.md): single-screen playground with brick platforms and the
hero star running/jumping with solid collision. Stage 0's debug asset screen
is still available via F1 for quick art checks. ESC quits everywhere.
"""
import sys

import pygame

from game import config
from game.assets import AssetError, load_assets
from game.clouds import RainSystem, spawn_clouds
from game.level import Level
from game.player import Player


def draw_debug_screen(screen: pygame.Surface, clock: pygame.time.Clock, assets) -> None:
    """Stage 0 asset-check grid (kept for quick verification of art)."""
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
        for surf in surfaces:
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

    # Stage 1/2 playground state.
    level = Level(assets.brick_variants, assets.brick_variants_margins)
    player = Player(assets, level.spawn_point)
    clouds = spawn_clouds(config.CLOUD_COUNT, assets, level.platforms, level.spawn_point)
    rain = RainSystem()
    show_debug = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return 0
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return 0
                elif event.key == pygame.K_F1:
                    show_debug = not show_debug
                elif not show_debug and event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    player.jump()
                elif not show_debug and event.key == pygame.K_r:   # reset field + clouds + rain
                    level = Level(assets.brick_variants, assets.brick_variants_margins)
                    player.reset()
                    clouds[:] = spawn_clouds(config.CLOUD_COUNT, assets, level.platforms, level.spawn_point)
                    rain.drops.clear()

        if show_debug:
            draw_debug_screen(screen, clock, assets)
        else:
            dt = min(clock.tick(config.FPS) / 1000.0, 1 / 30.0)   # clamp frame hitches
            screen.fill(config.level_background(0))
            level.draw(screen, assets.brick_variants)
            player.update(dt, pygame.key.get_pressed(), level.platforms)
            for cloud in clouds:
                cloud.update(dt, rain)
            rain.update(dt, level.platforms)
            rain.draw(screen, assets.drop)
            player.draw(screen)
            for cloud in clouds:
                cloud.draw(screen)

        pygame.display.flip()
        if show_debug:
            clock.tick(config.FPS)


if __name__ == "__main__":
    raise SystemExit(main())