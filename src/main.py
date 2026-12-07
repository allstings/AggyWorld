"""Aggy's World - Main entry point for the game."""

import pygame
from pygame.locals import QUIT, KEYDOWN, K_RETURN, K_SPACE, K_ESCAPE

# Initialize Pygame engine
pygame.init()
pygame.display.init()

# Game constants (will be imported from utils in future)
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 800
FPS = 60


def create_game_window():
    """Create and return the game window surface."""
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Aggy's World")
    return screen


def main():
    """Main function to start the game."""
    # Initialize Pygame
    create_game_window()
    
    # Import and run the game (will be implemented in subsequent tasks)
    print("Pygame engine initialized successfully!")
    print(f"Game window: {WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    print("Press any key to start playing...")
    pygame.key.wait_event(pygame.Event, KEYDOWN)
    
    # Game loop placeholder (will be implemented in game.py)
    run_game_loop()


def run_game_loop():
    """Placeholder for the main game loop."""
    clock = pygame.time.Clock()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
        
        # Update game state
        pass
        
        # Render frame
        pass
        
        # Cap the frame rate
        clock.tick(FPS)
    
    pygame.quit()


if __name__ == "__main__":
    main()
