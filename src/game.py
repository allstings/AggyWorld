"""Aggy's World - Core game loop and state management."""

import pygame
from pygame.locals import *
from typing import List, Dict, Any


class GameState:
    """Manages the current state of the game (menu, playing, paused, etc.)."""
    
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    VICTORY = "victory"


class Game:
    """Main game class handling the game loop and state management."""
    
    # Constants
    WINDOW_WIDTH = 800
    WINDOW_HEIGHT = 600
    FPS = 60
    
    def __init__(self):
        """Initialize the game."""
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        pygame.display.set_caption("Aggy's World")
        
        # Game state
        self.state = GameState.MENU
        self.running = True
        
        # Level tracking
        self.current_level_index = 0
        self.completed_levels: List[int] = []
        
        # Load all levels
        from level import load_level_data
        self.levels: Dict[int, Any] = {i: load_level_data(i) for i in range(1, 6)}
    
    def run(self):
        """Main game loop."""
        clock = pygame.time.Clock()
        
        while self.running:
            # Handle events
            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False
                elif event.type == KEYDOWN:
                    self._handle_input(event)
            
            # Update game state
            self._update()
            
            # Render the current state
            self._render()
            
            # Cap the frame rate
            clock.tick(self.FPS)
        
        pygame.quit()
    
    def _handle_input(self, event: pygame.event.Event):
        """Handle keyboard input events."""
        if event.key == K_RETURN or event.key == K_SPACE:
            self._transition_to_playing()
        elif event.key == K_ESCAPE and self.state != GameState.MENU:
            self._toggle_pause()
    
    def _transition_to_playing(self):
        """Transition from menu to playing state."""
        if self.current_level_index >= len(self.levels):
            # All levels completed - restart or show victory
            self.state = GameState.VICTORY
        else:
            self.state = GameState.PLAYING
    
    def _toggle_pause(self):
        """Toggle between playing and paused states."""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
    
    def _update(self):
        """Update game logic based on current state."""
        pass  # State-specific updates go here
    
    def _render(self):
        """Render the current game state to screen."""
        self.screen.fill((30, 30, 30))  # Dark background
        
        if self.state == GameState.MENU:
            self._render_menu()
        elif self.state == GameState.PLAYING or self.state == GameState.PAUSED:
            self._render_game()
        elif self.state == GameState.GAME_OVER:
            self._render_game_over()
        elif self.state == GameState.VICTORY:
            self._render_victory()
        
        pygame.display.flip()
    
    def _render_menu(self):
        """Render the main menu screen."""
        font = pygame.font.Font(None, 48)
        title = font.render("Aggy's World", True, (255, 215, 0))
        subtitle = pygame.font.Font(None, 24).render(
            "Press ENTER to Start", True, (255, 255, 255)
        )
        
        self.screen.blit(title, (self.WINDOW_WIDTH // 2 - title.get_width() // 2, 100))
        self.screen.blit(subtitle, (self.WINDOW_WIDTH // 2 - subtitle.get_width() // 2, 300))
    
    def _render_game(self):
        """Render the game screen."""
        # Placeholder for actual game rendering
        pass
    
    def _render_game_over(self):
        """Render the game over screen."""
        font = pygame.font.Font(None, 48)
        text = font.render("Game Over", True, (255, 0, 0))
        self.screen.blit(text, (self.WINDOW_WIDTH // 2 - text.get_width() // 2, 300))
    
    def _render_victory(self):
        """Render the victory screen."""
        font = pygame.font.Font(None, 48)
        text = font.render("You Win!", True, (0, 255, 0))
        self.screen.blit(text, (self.WINDOW_WIDTH // 2 - text.get_width() // 2, 300))
