"""Aggy's World - Input handling system."""

import pygame


class InputHandler:
    """Handles keyboard input for the game. Tracks pressed keys and just-pressed events."""
    
    def __init__(self):
        """Initialize the input handler with empty key states."""
        self.keys_pressed = {}  # Track which keys are currently pressed
        self.last_key_down = False  # Track if any key was pressed this frame
    
    def process_event(self, event: pygame.event.Event):
        """Process a single keyboard event. Call this for each KEYDOWN/KEYUP event."""
        if event.type == pygame.KEYDOWN:
            self.keys_pressed[event.key] = True
            self.last_key_down = True
        
        elif event.type == pygame.KEYUP:
            self.keys_pressed[event.key] = False
    
    def is_key_down(self, key: int) -> bool:
        """Check if a specific key is currently pressed."""
        return self.keys_pressed.get(key, False)
    
    @property
    def just_pressed(self) -> bool:
        """Return True if any key was just pressed in the current frame. 
        Call this once per frame to detect single-key presses."""
        result = self.last_key_down
        self.last_key_down = False
        return result
    
    def is_key_held(self, key: int) -> bool:
        """Alias for is_key_down for clarity."""
        return self.is_key_down(key)
    
    def handle_game_start(self) -> bool:
        """Check if the game should start. Returns True if STARTED (ENTER or SPACE pressed)."""
        if self.keys_pressed[pygame.K_RETURN] or self.keys_pressed[pygame.K_SPACE]:
            self.keys_pressed.pop(pygame.K_RETURN, None)  # Clear to prevent re-triggering
            self.keys_pressed.pop(pygame.K_SPACE, None)
            return True
        return False
    
    def handle_pause(self) -> bool:
        """Check if pause should be toggled. Returns True if ESC is pressed."""
        if self.keys_pressed[pygame.K_ESCAPE]:
            self.keys_pressed.pop(pygame.K_ESCAPE, None)  # Clear to prevent re-triggering
            return True
        return False
    
    def handle_movement(self):
        """Check movement input keys (LEFT and RIGHT arrow keys)."""
        return {
            'left': self.is_key_down(pygame.K_LEFT),
            'right': self.is_key_down(pygame.K_RIGHT)
        }
