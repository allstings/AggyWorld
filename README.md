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
optional sound effects can be added later in `assets/sounds/` (see below).

## Controls

| Key | Action |
|---|---|
| ← / → or A / D | Move left / right |
| ↑ / W / Space | Jump |
| Enter / Space | Start playing from the title screen; confirm on the Game Over menu |
| ↑ / ↓ on Game Over | Choose *Start Over* or *Quit Game* |
| R | Re-randomize the field (platforms, clouds, rain) |
| F1 | Toggle debug asset-check screen |
| ESC | Quit |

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
- Sound is optional: add `pickup.ogg`, `sun.ogg`, or `hit.ogg` to
  `assets/sounds/` and they will play automatically (rainbow collected, sun
  collected, rain hit). The game stays silent without them.