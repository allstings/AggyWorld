# Aggy's World

A platforming game built with Python and Pygame.

## Getting Started

### Installation

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the game:
   ```bash
   python src/main.py
   ```

## Project Structure

```
Aggy's World/
├── PLANNING.md              # Game plan and documentation
├── README.md                # Project documentation
├── requirements.txt         # Python dependencies
├── src/                     # Source code
│   ├── __init__.py          # Package init
│   ├── main.py              # Game entry point
│   ├── game.py              # Core game loop and state management
│   ├── player.py            # Player character class and behavior
│   ├── level.py             # Level data and layout definitions
│   ├── physics.py           # Collision detection, gravity, movement
│   └── utils/               # Shared utilities (constants, helpers)
├── assets/                  # Game assets
│   ├── sprites/             # Sprite sheets for characters and objects
│   ├── backgrounds/         # Level background images
│   ├── sounds/              # Sound effects and music
│   └── fonts/               # UI text rendering
└── levels/                  # Level definition files (data only)
    ├── level_01.json        # Level 1 layout data
    ├── level_02.json        # Level 2 layout data
    ├── level_03.json        # Level 3 layout data
    ├── level_04.json        # Level 4 layout data
    └── level_05.json        # Level 5 layout data
```

## Development Phases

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

## License

MIT License - See LICENSE file for details.
