"""Aggy's World - Player character class and behavior."""

import pygame
from typing import List, Dict, Any


class Player:
    """Player character with movement, physics, and sprite rendering."""
    
    # Movement constants (to be tuned per level)
    GRAVITY = 0.8
    JUMP_FORCE = -15
    MAX_FALL_SPEED = 12
    MOVE_SPEED = 5
    FRICTION = 0.8
    
    # Player dimensions
    SPRITE_WIDTH = 32
    SPRITE_HEIGHT = 32
    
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
        self.sprite_sheet: Any = None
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
        # Player bounding box
        player_rect = (self.x, self.y, self.SPRITE_WIDTH, self.SPRITE_HEIGHT)
        
        # Platform rectangle
        plat_x = platform.get('x', 0)
        plat_y = platform.get('y', 0)
        plat_width = platform.get('width', 100)
        plat_height = platform.get('height', 20)
        platform_rect = (plat_x, plat_y, plat_width, plat_height)
        
        # AABB collision detection
        if self._rects_overlap(player_rect, platform_rect):
            # Resolve collision based on overlap amounts
            prev_x = self.x - self.vx
            prev_y = self.y - self.vy
            
            prev_player_rect = (prev_x, prev_y, self.SPRITE_WIDTH, self.SPRITE_HEIGHT)
            
            # Calculate overlap on each axis
            overlap_x = min(prev_x + self.SPRITE_WIDTH, plat_x) - max(prev_x, plat_x)
            overlap_y = min(prev_y + self.SPRITE_HEIGHT, plat_y) - max(prev_y, plat_y)
            
            if overlap_x > 0 and overlap_y > 0:
                # Resolve collision on the axis with less overlap
                if overlap_x < overlap_y:
                    # Horizontal collision
                    if prev_x + self.SPRITE_WIDTH <= plat_x:
                        self.x = plat_x - self.SPRITE_WIDTH
                    else:
                        self.x = plat_x + plat_width - self.SPRITE_WIDTH
                    self.vx = 0
                else:
                    # Vertical collision
                    if prev_y + self.SPRITE_HEIGHT <= plat_y:
                        self.y = plat_y - self.SPRITE_HEIGHT
                        self.vy = 0
                        self.on_ground = True
                    else:
                        self.y = plat_y + plat_height - self.SPRITE_HEIGHT
                        self.vy = 0
    
    @staticmethod
    def _rects_overlap(rect1, rect2):
        """Check if two rectangles overlap (AABB collision detection)."""
        return (rect1[0] < rect2[2] and 
                rect1[2] > rect2[0] and 
                rect1[1] < rect2[3] and 
                rect1[3] > rect2[1])
    
    def get_rect(self) -> tuple:
        """Get the player's bounding rectangle."""
        return (int(self.x), int(self.y), self.SPRITE_WIDTH, self.SPRITE_HEIGHT)
    
    def draw(self, screen):
        """Draw the player sprite on the screen."""
        if self.sprite_sheet is None:
            # Fallback to a simple colored rectangle when no sprite sheet is loaded
            pygame.draw.rect(screen, (100, 150, 255), 
                           (int(self.x), int(self.y), self.SPRITE_WIDTH, self.SPRITE_HEIGHT))
        else:
            # Draw current animation frame from sprite sheet
            self._draw_sprite()
    
    def _draw_sprite(self):
        """Draw the current animation frame."""
        if self.sprite_sheet is None:
            return
        
        # Placeholder - will use actual frame calculations once sprite sheets are loaded
        pass
    
    def reset_to_start(self, start_x=50, start_y=300):
        """Reset player to starting position."""
        self.x = float(start_x)
        self.y = float(start_y)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
