"""
Diya_data_art.py

Concept: Maps dog breed traits to visual elements in a space-themed visualization using Pygame.
"""

import pygame
import csv
import sys
import os
import math
import random
# Importing our custom classes
from visual_objects import BreedStar, HerdingBreedStar, Constellation


# Constants
SCREEN_W = 1400
SCREEN_H = 900
# Updated to use only the 20-row subset of the data
CSV_FILE = 'akc-data-20.csv' 

def generate_mock_data():
    
    print("Generating mock dog data...")
    groups = ['Herding Group', 'Hound Group', 'Toy Group', 'Sporting Group', 'Terrier Group', 'Working Group']
    names = ['Golden Ret', 'Poodle', 'Bulldog', 'Beagle', 'Shepherd', 'Husky', 'Boxer', 'Pug', 'Collie', 'Labrador']
    data = []
    
    # Generate 20 rows of mock data for consistency
    for i in range(20):
        breed = {
            'breed': f"{random.choice(names)} {i}",
            'group': random.choice(groups),
            'popularity': str(random.randint(1, 100)),
            'energy_level_value': str(random.random()),
            'max_height': str(random.randint(10, 80)),
            'max_weight': str(random.randint(5, 60)),
            'trainability_value': str(random.random()),
            'grooming_frequency_value': str(random.random())
        }
        data.append(breed)
    return data

def load_breeds(filename):
    """
    Load and parse dog data from CSV file.
    Handles data cleaning, remapping the blank header, and error fallback.
    """
    breeds = []
    
    if not os.path.exists(filename):
        print(f"WARNING: '{filename}' not found.")
        return generate_mock_data()
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                print("CSV has no headers.")
                return generate_mock_data()
            
            for row in reader:
                clean_row = {}
                for k, v in row.items():
                    val = v.strip() if v else ''
                    
                    # FIX: The AKC CSV has a blank header for the first column (breed name).
                    # We map the blank key '' to 'breed'.
                    if k == '' or k is None:
                        clean_row['breed'] = val
                    else:
                        clean_row[k] = val
                
                # Checking if we have a valid breed name now
                if clean_row.get('breed'):
                    breeds.append(clean_row)
                    
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return generate_mock_data()
    
    if len(breeds) == 0:
        print("CSV loaded but no breeds found (check column names).")
        return generate_mock_data()
        
    print(f"Successfully loaded {len(breeds)} breeds from CSV.")
    return breeds

def create_stars(breeds, width, height):
    """
    Factory function to create objects from data.
    Arranges objects in a circular layout based on the data from the breed group.
    """
    stars = []
    
    # Organize data by group
    groups = {}
    for breed in breeds:
        grp = breed.get('group', 'Unknown')
        if grp not in groups:
            groups[grp] = []
        groups[grp].append(breed)
    
    if not groups: return []

    angle_step = (2 * math.pi) / len(groups)
    
    # Algorithm to place stars in spirals per group
    for idx, (grp_name, grp_breeds) in enumerate(groups.items()):
        grp_angle = idx * angle_step
        group_orbit = min(width, height) / 3.5
        
        cx = width / 2 + math.cos(grp_angle) * group_orbit
        cy = height / 2 + math.sin(grp_angle) * group_orbit
        
        for i, breed in enumerate(grp_breeds):
            ang = i * 0.5
            rad = 20 + (i * 15)
            x = cx + math.cos(ang) * rad
            y = cy + math.sin(ang) * rad
            
            # Keep within screen bounds
            x = max(50, min(width - 50, x))
            y = max(50, min(height - 50, y))
            
            # Logic to choose class type (Demonstrates Polymorphism potential)
            if grp_name == "Herding Group":
                s = HerdingBreedStar(x, y, breed)
            else:
                s = BreedStar(x, y, breed)
            stars.append(s)
    
    # Post-processing for Herding Stars (connect them together)
    herding = [s for s in stars if isinstance(s, HerdingBreedStar)]
    for star in herding:
        dists = [(other, math.hypot(star.x - other.x, star.y - other.y)) 
                 for other in herding if other != star]
        dists.sort(key=lambda x: x[1])
        star.connections = [d[0] for d in dists[:3]]
    
    return stars

def make_constellations(stars):
    """Group individual stars into Constellation objects (Composition)"""
    groups = {}
    for star in stars:
        grp = star.breed_data.get('group', 'Unknown')
        if grp not in groups: groups[grp] = []
        groups[grp].append(star)
    
    constellations = []
    for name, group_stars in groups.items():
        if group_stars:
            constellations.append(Constellation(group_stars, name))
    return constellations

def draw_ui(screen, font, selected, show_help):
    """Draws the HUD/Interface"""
    # Title
    title = pygame.font.Font(None, 36).render("Canine Constellation", True, (255, 255, 255))
    screen.blit(title, (20, 20))
    
    # Legend
    if show_help:
        y = 70
        legend = ["Size = Breed Mass", "Color = Energy Level", "Movement = Trainability", 
                  "Glow = Grooming Needs", "Yellow Ring = Herding Group"]
        for item in legend:
            screen.blit(font.render(item, True, (200, 200, 200)), (20, y))
            y += 30
            
    # Instructions
    ctrl = font.render("H=Toggle Help | Hover=Info | ESC=Exit", True, (150, 150, 150))
    screen.blit(ctrl, (20, screen.get_height() - 40))
    
    # Info Panel
    if selected:
        draw_info_panel(screen, font, selected)

def draw_info_panel(screen, font, star):
    """Draws detailed info box for selected breed"""
    w, h = 380, 200
    x, y = screen.get_width() - w - 20, 20
    rect = pygame.Rect(x, y, w, h)
    
    pygame.draw.rect(screen, (20, 20, 40), rect)
    pygame.draw.rect(screen, star.color, rect, 2)
    
    info_y = y + 15
    screen.blit(pygame.font.Font(None, 28).render(star.name, True, (255, 255, 255)), (x + 10, info_y))
    info_y += 35
    
    stats = [
        f"Group: {star.breed_data.get('group', 'Unknown')}",
        f"Energy: {star.energy:.2f} | Trainability: {star.trainability:.2f}",
        f"Size Index: {star.size:.1f} | Grooming: {star.grooming:.2f}"
    ]
    for line in stats:
        screen.blit(font.render(line, True, (220, 220, 220)), (x + 10, info_y))
        info_y += 25

def main():
    """Main execution function"""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption("Final Lab: Dog Data Visualization")
    font = pygame.font.Font(None, 22)
    clock = pygame.time.Clock()

    # Load Data & Create Objects
    breeds = load_breeds(CSV_FILE)
    stars = create_stars(breeds, SCREEN_W, SCREEN_H)
    constellations = make_constellations(stars)
    
    running = True
    selected = None
    show_help = True

    # Main Loop
    while running:
        dt = clock.tick(60) / 1000.0
        
        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_h:
                show_help = not show_help
                
        # Updates
        mx, my = pygame.mouse.get_pos()
        selected = None
        for c in constellations:
            c.update(dt)
            hovered = c.check_hover(mx, my)
            if hovered: selected = hovered

        # Drawing
        screen.fill((10, 10, 30)) # Deep space blue
        for c in constellations:
            c.display(screen)
        
        draw_ui(screen, font, selected, show_help)
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()