"""Aggy's World - Physics engine and utilities."""

import pygame
from typing import List, Dict, Any


class PhysicsEngine:
    """Handles physics calculations for the game world."""
    
    # Default gravity value (can be overridden per level)
    DEFAULT_GRAVITY = 0.8
    
    def __init__(self):
        """Initialize the physics engine."""
        self.gravity = self.DEFAULT_GRAVITY
        self.max_velocity = 12
    
    def apply_gravity(self, velocity: float) -> float:
        """Apply gravity to vertical velocity component."""
        new_velocity = velocity + self.gravity
        
        # Cap falling speed
        if abs(new_velocity) > self.max_velocity:
            return new_velocity * (self.max_velocity / abs(new_velocity)) if new_velocity != 0 else new_velocity
        
        return new_velocity
    
    def resolve_collision(self, player_rect, platform_rect) -> bool:
        """Resolve collision between player and platform.
        
        Returns True if collision is resolved, False otherwise.
        """
        # AABB collision check
        if (player_rect[2] > platform_rect[1] and 
            player_rect[1] < platform_rect[3] and
            player_rect[0] + player_rect[4] > platform_rect[0] and
            player_rect[0] < platform_rect[2]):
            
            # Determine collision side based on overlap amounts
            prev_player_bottom = player_rect[1] - 4  # Assuming player moved down (velocity)
            overlap_x = min(player_rect[0] + player_rect[4], platform_rect[2]) - max(player_rect[0], platform_rect[0])
            overlap_y = min(prev_player_bottom, platform_rect[3]) - max(player_rect[1], platform_rect[1])
            
            # Resolve collision on the axis with less overlap
            if overlap_x < overlap_y:
                # Horizontal collision
                if player_rect[2] < platform_rect[1]:  # Player was above before
                    player_rect[3] = platform_rect[1] - player_rect[4]
                else:
                    player_rect[0] = max(platform_rect[0], platform_rect[2] - player_rect[4])
            else:
                # Vertical collision
                if player_rect[1] < platform_rect[3]:  # Player was above before
                    player_rect[3] = platform_rect[1] - player_rect[4]
                else:
                    player_rect[0] = max(platform_rect[2], platform_rect[0] + player_rect[4])
            
            return True
        
        return False
    
    def check_overlap(self, rect1: tuple, rect2: tuple) -> bool:
        """Check if two rectangles overlap."""
        return (rect1[0] < rect2[2] and 
                rect1[2] > rect2[0] and 
                rect1[1] < rect2[3] and 
                rect1[3] > rect2[1])


class InputHandler:
    """Handles keyboard input for the game."""
    
    def __init__(self):
        """Initialize the input handler."""
        self.keys_pressed = {}
        self.last_key_down = False
    
    def process_event(self, event: pygame.event.Event):
        """Process a single keyboard event."""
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
        """Return True if any key was just pressed in the current frame."""
        result = self.last_key_down
        self.last_key_down = False
        return result
