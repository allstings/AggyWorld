# Aggy's World - Game Plan

## Overview

**Aggy's World** is a platforming game built with Python and Pygame. The game takes place on a single, non-scrolling playing field containing five distinct levels. Players control a character navigating across platforms to collect pickups and power-up to obtain the next level.

---

## Core Design Concepts

### Playing Field
- **Single-screen gameplay**: No scrolling; entire stage is visible at once
- **Fixed stage dimensions**: Consistent viewport for all 5 levels
- Clean, readable layout with clear visual hierarchy between platforms and obstacles

### Level Structure
The game consists of five progressively designed levels:

| Level | Name (Placeholder) | Focus / Difficulty | Key Features |
|-------|-------------------|-------------------|--------------|
| 1 | [TBD]             | Beginner            | Gentle introduction to movement, basic platforms, safe landing zones |
| 2 | [TBD]             | Introduction        | Introduces jumps between varying gaps, first obstacles |
| 3 | [TBD]             | Mid-game            | Faster pacing, more platforming variety, timed elements possible |
| 4 | [TBD]             | Challenge           | Tighter spacing, precision jumps, environmental hazards |
| 5 | [TBD]             | Advanced            | Complex platforming sequences, high difficulty, mastery of mechanics |

### Player Character
- **Aggy**: The protagonist
- **Movement**: Jump, walk/run (to be defined per level design)
- **Physics**: Gravity, momentum, collision with platforms and walls
- **Visuals**: Sprite-based character animation (animated frames from sprite sheet)

---

## Technical Stack

### Programming Language
- **Python 3.x** - Primary language for game logic

### Game Engine
- **Pygame** - Core rendering, input handling, physics, and event management

### Rendering & Animation
- **Sprite System**: All character and object visuals are sprite-based
- **Sprites**: Will be loaded from sprite sheets (provided in a future session)
- **Animation**: Frame-by-frame animation for character movement states
  - Idle
  - Run/Walk
  - Jump
  - Landing
  - Death / Reset

### Project Structure (Proposed)
```
Aggy's World/
├── PLANNING.md              # This document
├── src/
│   ├── __init__.py          # Package init
│   ├── main.py              # Game entry point
│   ├── game.py              # Core game loop and state management
│   ├── player.py            # Player character class and behavior
│   ├── level.py             # Level data and layout definitions
│   ├── physics.py           # Collision detection, gravity, movement
│   └── utils/               # Shared utilities (constants, helpers)
├── assets/                  # Game assets (to be populated later)
│   ├── sprites/             # Sprite sheets for characters and objects
│   ├── backgrounds/         # Level background images
│   ├── sounds/              # Sound effects and music
│   └── fonts/               # UI text rendering
├── levels/                  # Level definition files (data only)
│   ├── level_01.json        # Level 1 layout data
│   ├── level_02.json        # Level 2 layout data
│   ├── level_03.json        # Level 3 layout data
│   ├── level_04.json        # Level 4 layout data
│   └── level_05.json        # Level 5 layout data
├── README.md                # Project documentation
└── requirements.txt         # Python dependencies
```

---

## Asset Pipeline

### Sprite Sheets
- **Status**: Not yet provided
- **Next Step**: Player will supply sprite sheets for character and environment objects
- **Expected Format**: PNG or BMP sprites arranged in a grid
- **Naming Convention**: Will be standardized once the first sheet is reviewed

### Other Assets (Future)
| Category     | Examples                           |
|--------------|------------------------------------|
| Backgrounds  | Level backdrops, parallax layers   |
| Sounds       | Jump, land, collect, death, music    |
| Fonts        | UI text rendering                  |

---

## Development Phases (Outline)

### Phase 1: Foundation
- Set up project structure and Pygame window
- Implement core game loop with state management
- Create placeholder player controller and basic platform collision

### Phase 2: Player Mechanics
- Implement movement (walk, jump, gravity)
- Add sprite-based character rendering from sheet
- Create animation system for different states

### Phase 3: Level System
- Design level data structure (platforms, hazards, collectibles)
- Load and render each of the 5 levels
- Implement level loading/unloading between stages

### Phase 4: Polish & Expansion
- Add visual effects, sound integration
- Refine platform spacing, difficulty curves
- Complete all 5 levels with balanced gameplay

---

## Notes

- **Sprites**: All visuals will be sprite-driven. Sprite sheets will be provided in a later session and integrated into the animation system.
- **No Scrolling**: The entire stage is visible at once across all 5 levels, keeping gameplay focused and readable.
- **Data-Driven Levels**: Level layouts will be defined externally (JSON files), allowing easy iteration without code changes.

---

*This document is a living plan. It will evolve as development progresses.*
