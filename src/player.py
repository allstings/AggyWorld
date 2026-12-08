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
    
    # Animation constants
    ANIMATION_FRAMES_PER_STATE = 4  # Frames per animation state
    ANIMATION_SPEED = 10  # Frames per second
    ANIMATION_INTERVAL = 60 // ANIMATION_SPEED  # ms between frames
    
    def __init__(self, x: int, y: int):
        """Initialize the player at position (x, y)."""
        self.x = float(x)
        self.y = float(y)
        
        # Velocity
        self.vx = 0.0
        self.vy = 0.0
        
        # Grounded state
        self.on_ground = False
        
        # Sprite handling
        self.sprite_sheet: Any = None
        self.current_frame_index = 0
        self.animation_timer = 0
        
        # Animation state
        self.animation_state = "idle"  # idle, run, jump, landing
        self.facing_direction = 1  # 1 for right, -1 for left
        
        # Landing impact effect
        self.impact_flash: List[int] = []
    
    def load_sprite_sheet(self, sheet_path: str):
        """Load a sprite sheet image into memory."""
        try:
            self.sprite_sheet = pygame.image.load(sheet_path).convert_alpha()
            print(f"Loaded sprite sheet: {sheet_path}")
        except pygame.error as e:
            print(f"Error loading sprite sheet '{sheet_path}': {e}")
    
    def apply_input(self, keys_pressed):
        """Apply keyboard input to player movement."""
        # Horizontal movement with variable speed based on ground state
        if keys_pressed[pygame.K_LEFT]:
            self.vx -= 1.5
            self.facing_direction = -1
        elif not keys_pressed[pygame.K_RIGHT] and self.vx > 0:
            pass
        
        if keys_pressed[pygame.K_RIGHT]:
            self.vx += 1.5
            self.facing_direction = 1
        elif not keys_pressed[pygame.K_LEFT] and self.vx < 0:
            pass
        
        # Apply friction to horizontal velocity
        if self.on_ground or abs(self.vx) > 0.5:
            self.vx *= (1 - FRICTION * 0.167)  # Frame-rate independent friction
        
        # Jump mechanics with variable height control
        is_jump_held = keys_pressed[pygame.K_SPACE] or keys_pressed[pygame.K_UP]
        
        if is_jump_held and self.on_ground:
            self.vy = JUMP_FORCE
            self.on_ground = False
            self.animation_state = "jump"  # Switch to jump animation
        
        elif not is_jump_held and self.vy < 0:
            # Allow early jump release for variable height control
            if self.vy > -5:  # Only modify if still moving up or barely at peak
                self.vy = max(self.vy * 0.7, -2)  # Scale down upward velocity
    
    def update_animation_state(self):
        """Update animation state based on player conditions."""
        if not self.on_ground and abs(self.vx) < 0.5:
            self.animation_state = "jump"
        elif not self.on_ground and abs(self.vx) >= 0.5:
            # Airborne with horizontal movement - could add airborne animation here
            self.animation_state = "airborne" if hasattr(self, 'animation_states') else "jump"
        elif abs(self.vx) > 0.1:
            self.animation_state = "run"  # Running/walking
        else:
            self.animation_state = "idle"  # Stationary
    
    def apply_physics(self, platforms):
        """Apply gravity and resolve platform collisions."""
        # Apply gravity to vertical velocity
        self.vy += self.GRAVITY
        
        # Cap maximum fall velocity (prevent falling too fast)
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
                    # Vertical collision (landing)
                    if prev_y + self.SPRITE_HEIGHT <= plat_y:
                        self.y = plat_y - self.SPRITE_HEIGHT
                        self.vy = 0
                        self.on_ground = True
                        self.animation_state = "landing"
                        
                        # Trigger landing impact flash effect
                        self.impact_flash.append(255)  # White flash at max opacity
                    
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
    
    def update_animation(self):
        """Update animation frame based on current state and timing."""
        if self.sprite_sheet is None:
            return
        
        # Update animation timer
        self.animation_timer += 1
        
        # Determine how many frames to advance per tick
        frames_per_tick = ANIMATION_INTERVAL // self.ANIMATION_SPEED
        
        if self.animation_timer >= frames_per_tick and self.animation_state in ["idle", "run", "jump"]:
            self.animation_timer = 0
            
            # Calculate frame index based on current state
            num_frames = len(self._get_frame_indices_for_state(self.animation_state))
            
            if num_frames > 1:
                self.current_frame_index = (self.current_frame_index + 1) % num_frames
            else:
                self.current_frame_index = 0
    
    def _get_frame_indices_for_state(self, state: str) -> List[int]:
        """Get the list of frame indices for a given animation state.
        
        This allows different animations to be stored in the same sprite sheet.
        For example:
        - IDLE: frames [0, 1, 2, 3]
        - RUN: frames [4, 5, 6, 7]
        - JUMP: frames [8, 9, 10]
        - LANDING: frames [12, 13]
        
        The indices are calculated relative to the number of frames in each state.
        """
        # Define frame ranges for each animation state
        if state == "idle":
            return [0, 1, 2, 3]
        elif state == "run":
            return [4, 5, 6, 7]
        elif state == "jump":
            return [8, 9, 10]
        elif state == "landing":
            return [12, 13]
        else:
            # Default to idle frames for unknown states
            return [0, 1, 2, 3]
    
    def draw(self, screen):
        """Draw the player sprite on the screen."""
        if self.sprite_sheet is None or not hasattr(self, 'current_frame_index'):
            # Fallback to a simple colored rectangle when no sprite sheet is loaded
            color = (100, 150, 255)
            if self.animation_state == "jump":
                color = (150, 100, 200)
            elif self.animation_state == "landing":
                color = (200, 150, 100)
            pygame.draw.rect(screen, color, 
                           (int(self.x), int(self.y), self.SPRITE_WIDTH, self.SPRITE_HEIGHT))
        else:
            # Draw current animation frame from sprite sheet
            self._draw_sprite(screen)
    
    def _draw_sprite(self, screen):
        """Draw the current animation frame from the sprite sheet."""
        if self.sprite_sheet is None or not hasattr(self, 'current_frame_index'):
            return
        
        num_frames = len(self._get_frame_indices_for_state(self.animation_state))
        
        if num_frames == 0:
            return
        
        # Get the frame index for current animation state
        frame_indices = self._get_frame_indices_for_state(self.animation_state)
        frame_index = frame_indices[self.current_frame_index]
        
        try:
            sprite_rect = pygame.Rect(
                frame_index * self.SPRITE_WIDTH, 0, 
                self.SPRITE_WIDTH, self.SPRITE_HEIGHT
            )
            
            # Extract the sprite from the sheet
            sprite = pygame.transform.subsurface(self.sprite_sheet, sprite_rect)
            
            # Handle horizontal flipping for facing direction
            if self.facing_direction == -1:
                sprite = pygame.transform.flip(sprite, True, False)  # Flip horizontally
            
            # Draw the sprite on screen with proper positioning
            # Center the sprite at (self.x, self.y)
            draw_x = int(self.x) + (self.SPRITE_WIDTH - sprite.get_width()) // 2
            draw_y = int(self.y)
            
            screen.blit(sprite, (draw_x, draw_y))
            
        except pygame.error as e:
            print(f"Error drawing sprite: {e}")
            # Fallback to rectangle if sprite extraction fails
            color = (100, 150, 255)
            pygame.draw.rect(screen, color, 
                           (int(self.x), int(self.y), self.SPRITE_WIDTH, self.SPRITE_HEIGHT))
    
    def update_impact_flash(self):
        """Update the landing impact flash effect."""
        # Fade out the impact flash over 3 frames
        if self.impact_flash:
            if len(self.impact_flash) > 0:
                flash_value = self.impact_flash.pop() - 5  # Decrease opacity
                if flash_value < 0:
                    flash_value = 0
        
        return self.impact_flash[0] if self.impact_flash else 0
    
    def reset_to_start(self, start_x=50, start_y=300):
        """Reset player to starting position."""
        self.x = float(start_x)
        self.y = float(start_y)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.current_frame_index = 0
        self.animation_timer = 0
        self.animation_state = "idle"
        self.impact_flash = []
