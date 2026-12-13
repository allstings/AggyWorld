# AggyWorld

A single-screen, sprite-based platformer built with Python and pygame. Guide the
hero star across brick platforms, dodge patrolling rain clouds and their rain,
collect rainbow power-ups for points, and grab the sun to turn the tables on
the sky. See `PLANNING.md` for the full design and `TASKS.md` for the staged
development plan.

## Running the game

Requirements: **Python 3.10+** and **pygame 2.x**.

```bash
pip install pygame
python main.py
```

The game window is 608×800 (vertical). All art lives in `assets/sprites/`;
optional sound effects can be modified later in `assets/sounds/` (see below).

## Building a standalone executable

With **PyInstaller** installed (`pip install pyinstaller`), run from the
project root:

```bash
pyinstaller AggyWorld.spec
```

This produces a single-file `dist/AggyWorld.exe` with all sprites and sounds
bundled inside. Notes:

- The exe resolves bundled assets automatically (no `assets/` folder needed
  next to it) and works from any working directory.
- Your high score is saved to `highscore.md` **next to the executable** on
  first new best, so keep the exe in a writable folder.
- Built windowed (no console). If you ever need crash output while
  troubleshooting, set `console=True` in `AggyWorld.spec` and rebuild.

## Controls

| Key | Action |
|---|---|
| ← / → or A / D | Move left / right |
| ↑ / W / Space | Jump |
| Enter / Space | Start playing from the title screen; confirm on the Game Over menu |
| ↑ / ↓ on Game Over | Choose *Start Over* or *Quit Game* |
| R | Re-randomize the field (platforms, clouds, rain) |
| F1 | Toggle debug asset-check screen |
| ESC | During play: quit confirmation (*Yes, Quit* / *No, Continue*, UP/DOWN + ENTER; ESC again cancels). Otherwise: quit. |

## How to play

- You start each level with **5 hearts**. Touching rain costs one heart; a
  short invulnerability flicker follows each hit. Losing all hearts costs one
  of your **3 lives** and restarts the level (the HUD shows "N Lives Left").
  Losing all three lives ends the run at the Game Over screen — *Start Over*
  returns to the title screen, *Quit Game* exits.
- Your best-ever score is kept in `highscore.md` in the game directory and
  updated automatically whenever you beat it.
- **Rainbows** appear randomly on platforms — each is worth **+1000 points**.
- The **sun** super-power-up makes every cloud (and its rain) vanish and puts
  a rainbow on *every* platform for **15 seconds**, then the clouds return.
- A level completes when your cumulative score reaches its target: **15,000
  on level 1**, rising by 15,000 per level (30,000, 45,000, ...). Score is
  carried across levels; each new level brings a different platform layout,
  a rotating background color, and slightly more/faster clouds.

## Assets & sounds

- Sprite art in `assets/sprites/`: hero run/jump sheets, cloud sheet, brick
  variants, rainbow, sun, and the full-page `title.png` start screen.
- `heart.png` and `drop.png` are optional — generated placeholders are used
  until you drop real files with those names in.
- Sound is optional — drop any of these into `assets/sounds/` and they play
  automatically; the game stays silent without them:
  - `theme_loop.ogg` — opening-screen music (loops until the game starts or
    quits; resumes when you return to the title)
  - `tune_level_a.ogg` / `tune_level_b.ogg` — per-level background tunes that
    loop during play, alternating by level (level 1 = a, level 2 = b, …)
  - `menu_click.ogg` — Start on the title screen; Start Over / Quit Game on
    the Game Over menu
  - `game_over.ogg` — all lives exhausted
  - `powerup_countdown.ogg` — one blip per second during the sun power-up
    countdown; stops when it ends and plays alongside other effects
  - `jump.ogg` — hero jumps
  - `pickup.ogg`, `sun.ogg`, `hit.ogg` — rainbow, sun power-up, rain hit