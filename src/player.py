"""Aggy's World - Player character class and behavior."""

import pygame
from typing import Tuple, Optional


class Player:
    """Player character with movement, physics, and sprite rendering."""
    
    # Movement constants (to be tuned per level)
    GRAVITY = 0.8
    JUMP_FORCE = -15
    MAX_FALL_SPEED = 12
    MOVE_SPEED = 5
    FRICTION = 0.8
    
    def __init__(self, x: int, y: int):
        """Initialize the player at position (x, y)."""
        self.x = float(x)
        self.y = float(y)
        
        # Velocity
        self.vx = 0.0
        self.vy = 0.0
        
        # Grounded state
        self.on_ground = False
        
        # Sprite handling (to be initialized when sprite sheets are provided)
        self.sprite_sheet: Optional[pygame.Surface] = None
        self.current_frame_index = 0
        self.animation_timer = 0
    
    def apply_input(self, keys_pressed):
        """Apply keyboard input to player movement."""
        # Horizontal movement
        if keys_pressed[pygame.K_LEFT]:
            self.vx -= 1.5
        if keys_pressed[pygame.K_RIGHT]:
            self.vx += 1.5
        
        # Friction
        self.vx *= self.FRICTION
        
        # Jump
        if (keys_pressed[pygame.K_SPACE] or 
            keys_pressed[pygame.K_UP]) and self.on_ground:
            self.vy = self.JUMP_FORCE
            self.on_ground = False
    
    def apply_physics(self, platforms):
        """Apply gravity and resolve platform collisions."""
        # Apply gravity to vertical velocity
        self.vy += self.GRAVITY
        
        # Cap falling speed
        if self.vy > self.MAX_FALL_SPEED:
            self.vy = self.MAX_FALL_SPEED
        
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Check collision with platforms
        self.on_ground = False
        for platform in platforms:
            self._check_platform_collision(platform)
    
    def _check_platform_collision(self, platform):
        """Check if player collides with a platform."""
        # Simple AABB collision check
        # player rect: (self.x, self.y, 32, 48) - placeholder dimensions
        # platform rect: platform['x'], platform['y'], platform['width'], platform['height']
        
        player_right = self.x + 32
        player_bottom = self.y + 48
        
        plat_right = platform['x'] + platform['width']
        plat_bottom = platform['y'] + platform['height']
        
        # Check if rectangles overlap
        if (player_right > platform['x']) and (platform_right > self.x) and \
           (player_bottom > platform['y']) and (plat_bottom > self.y):
            
            # Determine collision side
            prev_x = self.x - self.vx
            prev_y = self.y - self.vy
            
            if prev_x + 32 <= platform['x'] or player_right >= plat_right:
                # Horizontal collision
                if prev_x + 32 <= platform['x']:
                    self.x = platform['x'] - 32
                else:
                    self.x = plat_right
                self.vx = 0
                
            elif prev_y + 48 <= platform['y'] or player_bottom >= plat_bottom:
                # Vertical collision
                if prev_y + 48 <= platform['y']:
                    self.y = platform['y'] - 48
                    self.vy = 0
                    self.on_ground = True
                else:
                    self.y = plat_bottom
                    self.vy = 0
    
    def get_rect(self) -> Tuple[int, int, int, int]:
        """Get the player's bounding rectangle."""
        return (int(self.x), int(self.y), 32, 48)
    
    def draw(self, screen: pygame.Surface):
        """Draw the player sprite on the screen."""
        if self.sprite_sheet is None:
            # Fallback to a simple rectangle when no sprite sheet is loaded
            pygame.draw.rect(screen, (100, 150, 255), 
                           (int(self.x), int(self.y), 32, 48))
        else:
            # Draw current animation frame from sprite sheet
            self._draw_sprite()
    
    def _draw_sprite(self):
        """Draw the current animation frame."""
        if self.sprite_sheet is None:
            return
        
        # Placeholder - will use actual frame calculations once sprite sheets are loaded
        pass
    
    def reset_to_start(self, start_x: int = 50, start_y: int = 300):
        """Reset player to starting position."""
        self.x = float(start_x)
        self.y = float(start_y)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
