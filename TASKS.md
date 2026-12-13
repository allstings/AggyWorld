# AggyWorld — Task Breakdown (Agile)

Derived from `PLANNING.md`. Development proceeds in stages, each ending with a **testable MVP** that must run and be manually verified before moving on. Tasks are ordered so the game is playable end-to-end as early as possible, then enriched.

Conventions:
- Each stage lists **Tasks**, an **MVP deliverable**, and **Acceptance criteria** (how to test it).
- "Done" for every task = code committed, runs without errors, behavior matches acceptance criteria.

---

## Stage 0 — Project Setup & Asset Pipeline

**Goal:** Runnable skeleton with real assets loaded and displayed.

### Tasks
- [x] Create project structure: `main.py`, `game/` package (`config.py`, `assets.py`, `states/`); sprite art lives in `assets/sprites/` (the `assets/` folder will also hold sounds, fonts and backgrounds later).
- [x] Add `config.py` with constants: window size (**608×800 vertical** — exactly 19 × 25 tiles at 32 px), FPS (60), tile/sprite size (32), scoring values, heart count, level target score, power-up timers, rotating per-level background colors.
- [x] Build asset loader module (`game/assets.py`): loads 32×32 individual sprites and slices horizontal sheets into frame lists — hero run 96×32 → 3 frames; hero jump 64×32 → 2 frames; cloud 96×32 → 3 frames. *Note: `bricksheet.png` turned out to be a 96×32 horizontal sheet of 3 brick variants — loader slices it the same way.*
- [x] Placeholder sprite generator for missing assets (`heart.png`, `drop.png` are generated until final art is supplied; drop in files with those names to replace).
- [x] Minimal pygame loop: opens window, shows title text, quits on ESC (Stage 0 debug asset-check screen with FPS counter).

### MVP (Stage 0)
A 608×800 vertical window opens showing all loaded sprites rendered as a debug grid/screen, with FPS counter; ESC exits cleanly.

**Acceptance test:** Run `python main.py` → a 608×800 vertical window appears, all sprite frames visible and correctly sliced (no cropping/misalignment), console prints loaded asset inventory, ESC quits without errors.

---

## Stage 1 — Player Movement & Platform Physics

**Goal:** The star runs and jumps across static brick platforms with solid collision.

### Tasks
- [x] Define level layout data (`game/level.py`): ground + platform positions in grid/tile coordinates for the vertical 608×800 playfield (exactly 19 × 25 tiles at 32 px); all vertical gaps ≤ 3 tiles so every platform is reachable.
- [x] Platform rendering with randomization: each platform is randomly composed of **1-, 2-, or 3-tile-wide brick segments** drawn from `bricksheet.png`'s 3 variants, so the playing field looks unique. (Collision treats a platform as one solid span regardless of visual segment count; jump physics/distance tuning comes later in the process.) Press **R** during play to re-randomise.
- [x] Implement player physics (`game/player.py`): gravity, horizontal velocity (←/→ or A/D), jump impulse (↑/Space/W on key-down only).
- [x] Implement AABB collision vs. platforms: land on top, block from sides/bottom; no falling through floors; stable grounded-state probe (no flicker while standing).
- [x] Animate hero: run frames while moving horizontally (96×32 run sheet), jump frame(s) while airborne (rising/falling pose from 64×32 jump sheet); flip sprite for left/right facing.
- [x] Player bounds-check: cannot leave the screen; falls off bottom respawn at spawn point (used from Stage 5).

*Headless verification passed: settles exactly on ground line, jump rise 104 px ≥ 96 px gap, repeated jumps, edge clamping, no sticking after overlap injection, 15 s random-input fuzz with zero platform overlaps.*

*Post-review bugfixes (verified): (1) brick renderer now fills **every** tile of each random 1–3-tile segment — previously only one brick per segment was drawn (~40–80% coverage), leaving invisible solid gaps; (2) sprite transparent margins are auto-measured on load (`content_margins`) and used to align rendering: bricks shift up so the visible surface sits exactly on the collision top edge, hero shifts down by its per-frame bottom margin so feet contact platforms with 0 px visual gap (works for flipped frames too). If final sprites are re-exported flush, alignment self-corrects — no code change needed. One-way platform pass-through deliberately deferred to physics tuning.*

### MVP (Stage 1)
Static single-screen level with bricks; star runs and jumps between platforms with correct animations and solid footing.

**Acceptance test:** Star stands on every platform without sinking or jittering; jump height reaches upper platforms; run/jump animations play at the right times; no tunneling through bricks at high speed; ESC still quits.

---

## Stage 2 — Cloud Enemies, Patrol & Rain Particles

**Goal:** The playfield is alive and dangerous.

### Tasks
- [x] Spawn N clouds (`game/clouds.py`) at random vertical positions — rejection-sampled to avoid platform overlap, cloud stacking, and the hero spawn column; animated from the cloud 96×32 sheet with per-cloud desync and direction-facing flip.
- [x] Horizontal patrol: randomised speed/direction per cloud (config CLOUD_MIN/MAX_SPEED), reverses at screen borders only.
- [x] Rain emitter (`RainSystem`): steady per-cloud emission (RAIN_INTERVAL) with speed jitter; droplets despawn on hitting platforms/ground or leaving the screen; hard cap MAX_RAIN_DROPS enforced.
- [x] Particle performance check: 5-minute simulated run — 12,500 droplets spawned, peak 32/600 active, zero leaks.

*Headless verification passed: spawn validity (no overlaps), 60 s patrol with 60 border reversals all exactly at edges, continuous emission, clean despawn at surfaces, full-scene render. **R** now resets field + clouds + rain.*

*Playtest tuning (post-Stage-2): cloud patrol speeds reduced 50% (70–140 → **35–70 px/s**), rain fall speed reduced twice by 25% (380 → 285 → **214 px/s**). Cloud spawning reworked so clouds **never share a horizontal plane with any platform** — spawn candidates are rejected unless their full-width patrol sweep clears every platform's vertical band, so clouds only exist in open bands above/below brick rows and can never fly through bricks (fixed a sub-pixel int/float drift found by stress testing). Stage 2 MVP re-verified headlessly at new speeds: measured fall speed within jitter band, **30-seed × 5-cloud spawn stress test with zero plane conflicts**, bounded patrols, clean surface despawn, stability runs with zero leaks.*

*Post-Stage-3 spawn fix (user request): clouds no longer spawn at the bottom of the screen where the hero starts — `spawn_clouds` now requires each cloud's full band to end at least one horizontal plane (one tile row) ABOVE the lowest surface (ground line), excluding the bottom-most open band. Verified headlessly: 50-seed × 5-cloud stress test, zero low spawns, zero plane conflicts; observed lowest spawn height y=634 (band between shelves and mid ledge).*

*Anti-bunching rule (user request): at most **two enemy clouds per horizontal plane** (`CLOUD_MAX_PER_PLANE = 2`). A "plane" is modelled as a connected group of vertically overlapping cloud bands, so chains of three (A~B~C) are rejected too — found and fixed via a 100-seed stress test that exposed chain clustering. Verified: 100 seeds × 5 clouds, every plane cluster ≤ 2 (histogram: 288 singletons, 106 pairs), all 5 clouds still spawn. **Follow-up fix:** the overlap-based model let extra clouds spread out over the tall region above the topmost platform; a "plane" is now each full open vertical band between merged platform rows regardless of its height (so the whole area above the top perch counts as one plane). Verified: 200-seed stress test — every band ≤ 2 clouds, top-band count never exceeds 2 (0–2 per seed), all 5 clouds still spawn on every seed.*

### MVP (Stage 2)
Clouds drift back and forth at random heights, visibly raining down while the player navigates platforms beneath them — no damage yet.

**Acceptance test:** Clouds never leave screen bounds or reverse mid-bounce incorrectly; rain streams continuously from each cloud; particles are visually falling and cleaned up (no memory/particle buildup over 5 minutes).

---

## Stage 3 — Hearts, Damage & Death/Restart

**Goal:** Losing is possible.

### Tasks
- [x] Heart HUD (`game/hud.py`): render 5 heart sprites at top of screen reflecting current lives; spent hearts shown as darkened placeholder variants (swap in final `heart.png` art when ready).
- [x] Rain–player collision detection with player hitbox shrunk 6 px inside the sprite rect for fairness; on hit: lose one heart, update HUD, 1.5 s invulnerability window (`INVULNERABLE_TIME`) with 10 Hz flicker to avoid instant multi-hits.
- [x] Death state: when hearts reach 0 → "Level Failed! Restarting level..." overlay frozen for 2.5 s (`FAIL_SCREEN_DURATION`), then the level auto-restarts (player respawned flush on ground, clouds re-spawned plane-safe, rain cleared, 5 hearts restored; score is cumulative and NOT rolled back — see Stage 5 scoring note).

*Headless verification passed: single hit = −1 heart with invuln window absorbing extra drops and no double-hits; death → frozen fail state → clean auto-restart (~2.5 s) at full hearts; 3 repeated death cycles clean; flicker/HUD render OK; 15 s random-input fuzz clean. Scene logic encapsulated in `game/playground.py` (also groundwork for Stage 5 state manager). Note: with the hero standing perfectly still, ambient clouds eventually rain over the spawn area and can drain hearts — by design (dodge!), worth confirming feel in playtest.*

### MVP (Stage 3)
Player can lose hearts from rain, see the HUD update, die at zero hearts, and have the level restart cleanly.

**Acceptance test:** Standing in rain drains one heart per contact window (not every frame); HUD hearts disappear correctly; at 0 hearts the level fully resets to a playable state with 5 hearts restored; no crash on repeated deaths.

---

## Stage 4 — Power-Ups: Rainbows & Sun Super-Power-Up

**Goal:** The core scoring loop works.

### Tasks
- [x] Rainbow pickup spawner (`game/powerups.py`): rainbows rest exactly on random platform surfaces (reachable by jumping, never inside bricks or off-screen), max `RAINBOW_MAX_ACTIVE = 3` at once, spawn timer + TTL despawn (`RAINBOW_TTL = 12 s`) with overlap-rejecting placement.
- [x] Rainbow pickup: **+1000 points** on collection; live HUD score readout top-right (`Score N / target`).
- [x] Sun super-power-up: rare timed spawns (never more than one on the field, `SUN_TTL = 8 s`); on collection → all clouds **and their rain vanish instantly**, a rainbow spawns **on every platform** (10 for LAYOUT_0), state lasts **15 seconds** with an on-screen countdown (`SUN BONUS Ns`); then normal spawning resumes and uncollected bonus rainbows clear.
- [x] Level completion check: reaching the **level target score** fires a "Level Complete!" overlay for 3 s, then the level restarts (placeholder transition — full flow in Stages 5–6).

*Post-acceptance tuning (user requests): sun bonus duration reduced from **30 s to 15 s** (`SUN_BONUS_DURATION = 15.0`); level targets now escalate per level instead of a flat 5000 — **level 1 = 15000 points**, +15000 for each subsequent level (**30000, 45000, ...**). Implemented as `config.LEVEL_TARGET_BASE` + `level_target_score(level_index)`; the HUD readout and completion check use the current level's target. Verified: targets compute to 15000/30000/45000 for levels 1–3, completion fires at ≥15000 on level 1.*

*Headless verification passed: pickups always rest on platform tops and stay on-screen; ≤ cap active simultaneously; rainbows AND sun both appear within a 45 s observation run; score increments exactly +1000 per rainbow; sun clears ALL clouds + rain, spawns exactly one rainbow per platform, awards no points itself, bonus lasts its full duration ± tolerance then resumes normal spawning with leftovers cleared; completion fires once at the level target and auto-restarts to a clean level (score 0, 5 hearts); render smoke across all HUD states + 15 s fuzz clean.*

### MVP (Stage 4)
Full scoring loop playable: collect rainbows for +1000 each, grab the sun to clear clouds and harvest rainbows everywhere for 15 seconds, and hit the level target (15000 on level 1) to trigger a simple "Level Complete" message.

**Acceptance test:** Rainbows are reachable (not spawning inside bricks/off-screen); score increments exactly +1000 per rainbow; sun effect clears ALL clouds, spawns one rainbow per platform, and the rainbows remain collectible for 15 s ± small tolerance; at ≥ the level target (15000 on level 1) the level-complete condition fires once.

---

## Stage 5 — Game States: Start Screen & Level Progression

**Goal:** The complete game loop from title to next level.

### Tasks
- [x] State manager (`game/states/` package): `START` → `PLAYING`; Stage 3 death-restart logic stays inside `PLAYING` (Playground), level-complete transitions handled there via `level_index`.
- [x] Start screen: full-page user art **`title.png`** (608×800) with a pulsing "Press ENTER/SPACE to play" prompt on the **left side ~two thirds down** (nudged 20 px UP from that base position per user request); text-only fallback if the art is ever missing. ENTER or SPACE starts a fresh run from level 1.
- [x] Multiple levels defined (platform layouts) with **rotating background colors** per level — `LAYOUT_0` + new `LAYOUT_1` cycled by level index; backgrounds rotate via the existing palette. *User-verified in playtest: LAYOUT_1 confirmed distinct and fair.*
- [x] Level complete → advance to next level (new layout + new background color; reset player/clouds/hearts — score carries over cumulatively, see scoring note below). **End-of-levels decision: endless cycling** — layouts and backgrounds repeat after their lists are exhausted while targets keep escalating (no "You Win" screen); documented in PLANNING.md.

*Headless verification passed: title.png loads at 608×800; START renders and ENTER/SPACE begin gameplay from a clean slate; ESC quits; completing level 1 advances to level index 1 with a DIFFERENT platform layout, rotated background color, no leaked rain or duplicate clouds (checked on the exact advance frame); death restart keeps the SAME level index and fully resets; render smoke in both states.*

*Bugfix (user-reported, post-Stage-5): when the sun bonus elapsed, the cloud enemies never came back — the level continued with an empty sky. `Playground` now detects the bonus-expiry transition and re-spawns a fresh plane-safe cloud set (`CLOUD_COUNT`) so the field is dangerous again; returned clouds respect all spawn rules (plane clearance, ground buffer, max-two-per-plane) and resume raining. Verified headlessly: clouds stay absent through the full 15 s window, return at expiry with rain resuming, and a second sun cycle works identically.*

*Scoring fix (user request, post-Stage-5): score is now **cumulative for the whole run** instead of resetting per level — level targets act as absolute thresholds. Level 1 completes at 15000 total; level 2 BEGINS with those 15000 points and completes at 30000; finishing level 5 means a final score of **75000**. Score is also not rolled back on death restart (only hearts/field reset); only a fresh run from the start screen begins back at 0. Verified headlessly: L1→L2 advance keeps score 15000, second completion fires exactly at cumulative 30000, HUD shows `Score 15000 / 30000` on level 2.*

### MVP (Stage 5)
Full loop: start screen → play level 1 → complete at its target (15000 pts) → level 2 (target 30000) with different layout and background color → die/restart works throughout.

**Acceptance test:** Start screen launches gameplay on key press; completing a level visibly changes both platform layout and background color and carries the score over cumulatively (level 2 starts at 15000 / target 30000); dying mid-level restarts that level correctly; returning to the start screen (if supported) fully resets state; no unintended state leakage between levels (leftover particles, clouds).

---

## Stage 6 — Polish & Final Playtest

**Goal:** Ship-quality feel within scope.

### Tasks
- [x] Optional juice: **score pop-ups** (`ScorePopups` in `game/hud.py`) — floating "+1000" / "SUN POWER!" labels that rise and fade on pickup; **optional sound hooks** (`game/sfx.py`) — drop `pickup.ogg`, `sun.ogg`, `hit.ogg` into `assets/sounds/` and they play automatically (silent no-op otherwise); **difficulty ramp per level** — +1 cloud per level (capped at 9) and patrol speed ×(1 + 0.15/level) capped at ×2.0 (`config.cloud_count_for` / `cloud_speed_range_for`, applied on level start AND sun-bonus cloud return). Rain density reviewed — no change needed; invulnerability flicker already in place from Stage 3.
- [x] Difficulty balance pass: theoretical collection rate (~15 rainbows/min at spawn cap ≈ 15000 pts/min) makes level 1's 15000 require ~1–2 min of active play; sun bonus (up to +10000 in one grab) feels impactful; verified a max-rate collector advances cleanly through 28+ levels with the ramp applied at every transition.
- [x] Edge-case sweep: jump-request spam every frame (gated by `on_ground`, no crash); both arrows held simultaneously (deterministic left-priority movement, stays in bounds); restart spam (`new_field` every frame for 2 s then normal play — clean state); window-close/ESC paths handled in the main loop.
- [x] README with run instructions and controls ([README.md](README.md)): requirements, how to run, control table, rules summary, optional `heart.png`/`drop.png` replacements and sound-file hooks.

### MVP (Final)
A polished, playable game matching every requirement in PLANNING.md.

**Acceptance test (full requirements checklist):** start screen present; sprite-based star/bricks/clouds/rainbows/sun/hearts all from user assets; clouds patrol randomly and rain downward; rainbow = +1000; sun clears clouds + rainbow per platform for 15 s; 5 hearts, death restarts level; reaching the level target (15000 on level 1, escalating) completes level; background color rotates per level; stable 60 FPS with no crashes during a 10-minute play session.

---

## Refinement

Post-launch refinements, to be scheduled after user go-ahead.

### Tasks
- [x] **Lives system**: implemented — `config.START_LIVES = 3`; lives live on the Playground (reset only when a fresh run starts from the title screen, surviving level changes and death restarts). Exhausting all hearts costs one life; the HUD shows "N Lives Left" text under the hearts row (`hud.draw_lives`). Losing the third life flags `Playground.game_over` for the state manager.
- [x] **Game Over screen**: implemented — new GAME_OVER state in `game/states/`: frozen final field dimmed behind "GAME OVER", final score, all-time high score, and a keyboard menu (UP/DOWN to choose, ENTER to confirm) with "Start Over" (returns to the opening screen for a fresh run) and "Quit Game" (exits).
- [x] **High Score**: implemented — new `game/highscore.py` persists the best-ever score in `highscore.md` at the project root (`config.HIGH_SCORE_PATH`; created on first write, missing/corrupt file reads back as 0). Updated immediately whenever a run beats the stored best, so even quitting mid-run keeps the new best; shown on the Game Over screen.

### Sound Enhancements (added after user playtest — complete)
- [x] **Opening theme**: `theme_loop.ogg` loops on the title screen via `pygame.mixer.music` until the game starts or quits; it resumes whenever the player returns to the opening screen (e.g. via Start Over).
- [x] **Game Over sting**: `game_over.ogg` plays the moment all lives are exhausted and the Game Over screen appears.
- [x] **Menu clicks**: `menu_click.ogg` on Start at the title screen and on confirming either Start Over or Quit Game at the Game Over menu.
- [x] **Jump sound**: `jump.ogg` plays only when a jump actually fires (grounded); mid-air key presses stay silent. `Player.jump()` now returns a bool to gate it.
- [x] **Power-up countdown tick**: `powerup_countdown.ogg` plays once per second while the sun power-up timer counts down (`Playground._update_countdown_tick`, keyed off whole-second changes) and stops when the countdown ends — including cutting a still-ringing clip on level restart. The blip runs on its own mixer channel (`Sfx.play_tick`/`stop_tick`) so it plays **concurrently** with `pickup.ogg` or any other effect grabbed mid-countdown.
- [x] **Per-level background tunes**: `tune_level_a.ogg` / `tune_level_b.ogg` loop on the shared music channel during play, alternating by level (level 1 = a, level 2 = b, level 3 = a, …; `Sfx.play_level_tune(level_index)`). The tune starts at run start, swaps when a level completes (`Playground`'s complete→advance branch), and keeps playing uninterrupted across mid-level death restarts. Music stops on Game Over (before the sting) and is replaced by the title theme when returning to the opening screen.
- Supporting refactor: shared single-instance sound bank (`sfx.get_sfx()`) so Playground and GameManager load the files once; all new hooks follow the existing optional/silent-no-op pattern in `game/sfx.py`.

### Quit Confirmation (added after user playtest — complete)
- [x] **ESC quit confirmation**: pressing ESC during a level no longer quits outright — a new PAUSED state freezes and dims the level behind "Quit Game? / Do you really wish to quit?" with two options: **Yes, Quit** (terminates the game, stopping the music) and **No, Continue** (returns to the level in play). UP/DOWN chooses, ENTER confirms; ESC while paused also backs out. The default highlight is *No, Continue* so an accidental ENTER cannot end a run. Gameplay (hero, clouds, rain, timers) is fully frozen while paused, and the level tune keeps playing since the player is still in the level.

**Quit-confirmation MVP:** mid-level ESC shows the confirmation instead of quitting; both options behave as specified; the level resumes exactly where it left off when continuing. Headless test passed (PAUSED freeze verified over 2 simulated seconds, default-safe highlight, Yes-quits + stops music, No/ESC-resume, draw path renders).

### Standalone Packaging (PyInstaller — complete)
- [x] **`AggyWorld.spec`**: one-file Windows build (`pyinstaller AggyWorld.spec` → `dist/AggyWorld.exe`, ~28 MB) bundling the whole `assets/` tree as read-only data; windowed (no console), tkinter excluded.
- [x] **Freeze-aware paths** so the exe actually runs standalone: bundled assets resolve from `sys._MEIPASS` via `config.RESOURCE_DIR` (`ASSET_DIR`, `sfx.SOUND_DIR`); writable user files stay outside the bundle — `highscore.md` is written next to the executable (`config._app_root()`). Development behavior unchanged (paths still resolve to the project root).

**Packaging MVP:** double-clickable exe launches from any working directory with all sprites/sounds intact. Verified: clean PyInstaller 6.22.2 build; exe smoke-tested from an unrelated cwd — stable window for 30+ s, no crashes.

**Sound MVP:** title theme loops on the opening screen and stops when play begins or the game quits; jump/menu/game-over cues fire at the right moments; one countdown blip per second during the sun bonus, stopping cleanly at expiry; A/B level tunes alternate per level and swap only at level boundaries; missing files remain silent no-ops. Headless tests passed: full lifecycle with seven `.ogg` files present (title → play → jumps → 3 deaths → Game Over → Start Over → quit), a tick-cadence test (15 ticks over the 15 s bonus, one stop at expiry, no late ticks), and a tune-wiring spy test with all ten audio files present (level 1 → a, level 2 → b, level 3 → a; no retrigger on death restarts; music stops before the game-over sting; theme resumes via Start Over).

### MVP (Refinement)
A three-lives run plays through: hearts exhausted → life lost (HUD shows lives remaining); third death → Game Over screen offering Start Over / Quit; quitting or starting over returns to the opening screen with a fresh state. High score persists in `highscore.md` across game sessions and updates when beaten.

**Acceptance test:** losing all hearts decrements lives and restarts the level without ending the run; HUD text reflects current lives; third death shows Game Over with both options functional (Start Over resets to opening screen, Quit exits); high score survives closing and relaunching the game and matches the best session score.

---

## Summary of MVP Checkpoints
| Stage | Testable Milestone |
|---|---|
| 0 | Window + all assets correctly loaded/sliced |
| 1 | Star runs/jumps on bricks with animations |
| 2 | Clouds patrol and rain (no damage yet) |
| 3 | Hearts, damage, death → level restart |
| 4 | Rainbow/sun scoring loop; level-target completion fires (15000 on level 1) |
| 5 | Start screen + multi-level progression w/ rotating backgrounds |
| 6 | Polished full-requirements playtest pass |

---
*Headless verification passed: ramp arithmetic exact at levels 1/5/9 (counts and speed caps); pop-up appears on pickup and expires; sfx no-op safe without audio files; 10-minute stability sim — zero exceptions, peak rain 56/600 drops, score always a multiple of 1000, deaths restart cleanly; 28-level progression run with per-transition cloud-count/speed checks.*

*Status: **COMPLETE** — all six stages plus the Refinement stage are done, headless-verified, and confirmed by the user's final playtest (lives flow, Game Over screen/menu, persistent high score). The Sound Enhancements round (theme loop, game-over sting, menu clicks, jump cue) is also code-complete, headless-verified with all seven audio files present, and awaiting the user's playtest confirmation. Further ideas can be tracked as a future Refinement round.*