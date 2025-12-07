"""
visual_objects.py
Classes for the Dog Breed Visualization Project.
Contains the BreedStar, HerdingBreedStar, and Constellation classes.
"""

import pygame
import math
import random

class BreedStar:
    """
    Represents a single dog breed as a star.
    Attributes:
        x, y: Position coordinates
        size, color: Visual properties derived from data
        orbit metrics: Movement behavior derived from trainability
    """
    
    def __init__(self, x, y, breed_data):
        self.x = x
        self.y = y
        self.base_x = x
        self.base_y = y
        self.breed_data = breed_data
        
        # Data extraction
        self.name = breed_data.get('breed', 'Unknown')
        
        # Helper to safely get float values
        def get_float(key, default):
            try:
                return float(breed_data.get(key, default))
            except (ValueError, TypeError):
                return default

        self.popularity = get_float('popularity', 100)
        self.energy = get_float('energy_level_value', 0.5)
        
        # Calculate visual properties from data
        h = get_float('max_height', 50)
        w = get_float('max_weight', 20)
        self.size = (h + w) / 2
        
        self.trainability = get_float('trainability_value', 0.5)
        self.grooming = get_float('grooming_frequency_value', 0.3)
        
        self.radius = self.calc_radius()
        self.color = self.calc_color()
        self.glow_radius = self.radius + (self.grooming * 20)
        
        # Movement physics based on trainability
        self.orbit_speed = self.trainability * 0.02
        self.orbit_radius = self.trainability * 30
        self.angle = random.uniform(0, 2 * math.pi)
        self.pulse = random.uniform(0, 2 * math.pi)
        
        self.hovered = False
        
    def calc_radius(self):
        """Map physical size to star radius"""
        min_r = 5
        max_r = 25
        norm = max(0, min(1, (self.size - 20) / 80))
        return min_r + (norm * (max_r - min_r))
    
    def calc_color(self):
        """Map energy level to star color (Blue=Calm, Red=Energetic)"""
        if self.energy < 0.33:
            r = int(50 + self.energy * 200)
            g = int(100 + self.energy * 200)
            b = 255
        elif self.energy < 0.66:
            adj = (self.energy - 0.33) * 3
            r = int(150 + adj * 105)
            g = 255
            b = int(150 - adj * 150)
        else:
            adj = (self.energy - 0.66) * 3
            r = 255
            g = int(200 - adj * 100)
            b = 50
        return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
    
    def update(self, dt):
        """Update position based on orbital mechanics"""
        self.angle += self.orbit_speed
        offset_x = math.cos(self.angle) * self.orbit_radius
        offset_y = math.sin(self.angle) * self.orbit_radius
        
        self.x = self.base_x + offset_x
        self.y = self.base_y + offset_y
        self.pulse += 0.05
    
    def display(self, screen):
        """Render the star and its glow to the screen"""
        # Glow effect
        glow_col = tuple(min(255, c + 50) for c in self.color)
        alpha = int(50 + 30 * math.sin(self.pulse))
        
        for i in range(3):
            glow_surf = pygame.Surface((int(self.glow_radius * 2), int(self.glow_radius * 2)), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*glow_col, alpha // (i + 1)), 
                             (int(self.glow_radius), int(self.glow_radius)), 
                             int(self.glow_radius) - i * 5)
            screen.blit(glow_surf, (int(self.x - self.glow_radius), int(self.y - self.glow_radius)))
        
        # Main body
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.radius))
        
        # Hover state
        if self.hovered:
            pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), 
                             int(self.radius), 2)
            self.draw_label(screen)
    
    def draw_label(self, screen):
        """Draw text label when hovered"""
        font = pygame.font.Font(None, 24)
        txt = font.render(self.name, True, (255, 255, 255))
        txt_rect = txt.get_rect(center=(int(self.x), int(self.y - self.radius - 20)))
        
        pad = 5
        bg = txt_rect.inflate(pad * 2, pad * 2)
        pygame.draw.rect(screen, (0, 0, 0, 180), bg)
        pygame.draw.rect(screen, self.color, bg, 2)
        screen.blit(txt, txt_rect)
    
    def check_hover(self, mouse_x, mouse_y):
        """Check collision with mouse cursor"""
        dx = mouse_x - self.x
        dy = mouse_y - self.y
        dist = math.sqrt(dx**2 + dy**2)
        self.hovered = dist <= self.radius
        return self.hovered


class HerdingBreedStar(BreedStar):
    """
    Subclass of BreedStar. 
    Demonstrates Inheritance.
    Special behavior: Moves faster and connects lines to other herding dogs.
    """
    
    def __init__(self, x, y, breed_data):
        super().__init__(x, y, breed_data)
        # Unique behavior for subclass: Faster movement
        self.orbit_speed *= 1.5
        self.orbit_radius *= 1.3
        self.connections = []
        
    def display(self, screen):
        # Unique visualization: Network lines
        for other in self.connections:
            pygame.draw.line(screen, (*self.color, 100), 
                           (int(self.x), int(self.y)),
                           (int(other.x), int(other.y)), 1)
        
        super().display(screen)
        # Unique visualization: Yellow Ring
        pygame.draw.circle(screen, (255, 255, 0), 
                         (int(self.x), int(self.y)), 
                         int(self.radius) + 3, 1)


class Constellation:
    """
    Container class for groups of stars.
    Demonstrates Composition (Has-A relationship with BreedStars).
    """
    
    def __init__(self, stars, name="Constellation"):
        self.stars = stars # Composition: Constellation "has" stars
        self.name = name
        self.visible = True
        
    def update(self, dt):
        if self.visible:
            for star in self.stars:
                star.update(dt)
    
    def display(self, screen):
        if not self.visible:
            return
            
        # Draw constellation lines
        if len(self.stars) > 1:
            for i in range(len(self.stars)):
                # Connect to nearest 2 neighbors in the list
                for j in range(i + 1, min(i + 3, len(self.stars))):
                    x1, y1 = int(self.stars[i].x), int(self.stars[i].y)
                    x2, y2 = int(self.stars[j].x), int(self.stars[j].y)
                    pygame.draw.line(screen, (100, 100, 150, 50), (x1, y1), (x2, y2), 1)
        
        for star in self.stars:
            star.display(screen)
    
    def check_hover(self, mx, my):
        for star in self.stars:
            if star.check_hover(mx, my):
                return star
        return None