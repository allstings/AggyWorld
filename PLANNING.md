# AggyWorld — Planning Document

## Game Concept

**AggyWorld** is a simple single-screen, sprite-based 2D platformer built with Python and pygame. The player controls a **star** character that jumps between static brick platforms to collect power-ups while avoiding rain clouds and the rain they emit.

### Core Gameplay
- **Single screen**: one fixed playfield per level; no scrolling camera.
- **Player (the Star)**: runs left/right and jumps between platforms, governed by basic gravity and collision physics.
- **Platforms (Bricks)**: static platforms arranged across the playfield to hop between. Brick sprites are randomly selected from `bricksheet.png` as 1-, 2-, or 3-tile-wide combinations, so each level's playing field looks unique.
- **Enemies (Rain Clouds)**: clouds spawn at random vertical positions on the playfield, moving horizontally (left→right / right→left) and bouncing off the screen borders while continuously emitting rain particle effects downward.
- **Hazard (Rain particles)**: touching emitted rain costs the player a heart.

### Scoring & Power-Ups
| Item | Effect |
|---|---|
| 🌈 Rainbow power-up | Appears randomly on the playfield; **+1000 points** per pickup. |
| ☀️ Sun super-power-up | All cloud enemies vanish and **a rainbow appears on every platform for 15 seconds**, allowing rapid scoring. |

### Lives & Level Flow
- Player starts each round with **5 hearts**.
- Losing all hearts → the level restarts from the beginning.
- A **level is completed at its target score**: 15000 points on level 1, growing by 15000 per subsequent level (30000, 45000, ...).
- Score is **cumulative for the whole run**: level targets are absolute thresholds (level n completes at 15000 × n total), so level 2 starts with the 15000 already earned and finishing level 5 means a final score of 75000. Score is not rolled back on death; only a fresh run restarts at 0.
- Levels rotate through different **background colors**.
- End-of-levels behavior: **endless cycling** — platform layouts and background colors repeat once their lists are exhausted while target scores keep escalating (no "You Win" screen).

### Screens / Game States
1. **Start screen** — title, brief instructions, press-key-to-play prompt.
2. **Gameplay screen** — HUD showing score and hearts (heart sprites), plus the playfield.
3. **Level complete transition** — advance to next level with a new background color.
4. **Game over / restart** — when all hearts are lost, restart the current level.

### Visuals
- Fully **sprite-based**: player, bricks, clouds, rain particles, rainbows, sun, and hearts all rendered from sprite images/sprite sheets.
- **Asset specifications** (user-supplied):
  - Individual sprites are each **32×32 pixels** (power-ups, HUD icons, etc.).
  - `bricksheet.png` is a **96×32 horizontal sheet of 3 brick tiles**; platforms randomly use 1-, 2-, or 3-tile combinations for visual variety.
  - Hero star animations via two **horizontal** sprite sheets (frames laid out left→right):
    - **64×32 px sheet** — jump animation (two 32×32 frames).
    - **96×32 px sheet** — run animation (three 32×32 frames).
  - Cloud enemy animation via one **horizontal 96×32 px sprite sheet** (three 32×32 frames).
- Rotating background color per level for visual variety.

## Toolchain
- **Language**: Python 3.x
- **Library**: pygame (rendering, input, event loop, clock)
- **Assets**: user-provided 32×32 individual sprites plus horizontal animation sprite sheets (hero: 64×32 jump, 96×32 run; cloud enemy: 96×32); stored under `assets/sprites/`, with the `assets/` folder also reserved for sounds, fonts and backgrounds. Placeholder sprites are generated for any asset not yet supplied.
- **Platform**: Windows; windowed playfield in a **vertical orientation of 608×800 px** (width × height — 19 × 25 tiles at 32 px), accommodating the vertical layout of platforms and descending rain.

## Project Objectives
1. Produce a runnable, self-contained pygame game in this workspace (`D:\Temp\AggyWorld`).
2. Implement core mechanics: player movement/jump physics, platform collision, patrolling clouds, downward rain particles, and heart/score HUD.
3. Implement power-ups (rainbow +1000 pts; sun → clears clouds and spawns a rainbow on each platform for 15 s).
4. Implement game flow: start screen → gameplay → level complete → next level (new background color) → restart-on-death loop.
5. Keep the code clean, modular, and easily extensible for additional levels/sprites.

## Suggested Next Steps (for review)
1. Asset locations confirmed: sprites in `assets/sprites/`; horizontal sheets sliced left→right at 32 px intervals.
2. Set up project skeleton (main loop, game-state manager, config constants).
3. Build player physics + platform collision first, then clouds/rain, power-ups, HUD, and screen flow in order.

---
## Current Status (end of session 2026-12-13)
- **COMPLETE**: all six stages plus post-launch rounds — Refinement (lives with HUD text, Game Over screen with Start Over / Quit Game, persistent `highscore.md` high score), full sound integration (theme loop, A/B per-level tunes, menu/jump/game-over/countdown cues from ten optional `.ogg` files), ESC quit-confirmation during play, and standalone PyInstaller packaging (`AggyWorld.spec` → single-file exe) — are code-complete, headless-verified, build-tested, and confirmed by the user's playtests. The game is feature-complete against this plan.
- Run with `python main.py`; see `README.md` for controls and optional asset/sound replacements.
- Project layout: `main.py`, `game/` (`config.py`, `assets.py`, `level.py`, `player.py`, `clouds.py`, `playground.py`, `hud.py`, `powerups.py`, `states/`), sprite art in `assets/sprites/`.

*Plan reviewed and approved; execution tracked in TASKS.md.*