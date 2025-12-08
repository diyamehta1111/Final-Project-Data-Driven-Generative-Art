Canine Constellation: Data-Driven Generative Art
Project Summary
This project implements an interactive generative art visualization using Object-Oriented Programming (OOP) and Pygame to interpret dog breed characteristics from a CSV dataset. Each dog breed is modeled as a dynamic "star" within a space-themed visualization, with its appearance, movement, and grouping dictated entirely by its real-world traits like energy, size, and trainability.

1. Data Source and Mapping 
The visualization is built on a subset of the Dog Breed Characteristics dataset (specifically the first 20 rows of the AKC data, saved as akc-data-20.csv).

The data columns were carefully mapped to visual properties to create a cohesive and aesthetic system:

Data Column	Visual Property	Mapping Logic
max_height / max_weight	Star Radius (Size)	The average of the maximum height and weight determines the physical size of the star on the screen. (Larger breeds = Larger stars)
energy_level_value	Star Color	Mapped on an RGB gradient from deep blue (low energy/calm) to bright red (high energy/active).
trainability_value	Orbital Speed & Radius (Movement)	Dictates how fast and how far the star orbits its central anchor point. (High trainability = Faster, wider, more stable movement)
grooming_frequency_value	Glow/Aura Radius	Controls the size and intensity of the soft light effect around the star. (High grooming needs = Larger, more pronounced glow)
group	Constellation Grouping & Position	Stars are initially grouped and positioned in circular clusters based on their AKC breed group (e.g., "Working Group," "Toy Group").

Export to Sheets

2. Object-Oriented Design (OOP) 
The code is strictly organized into two files and fulfills all OOP requirements, including the extra credit sections:

visual_objects.py (Class Definitions)
Class	Role & Key Methods	OOP Principle
BreedStar	
The base class for all visual elements.


Methods: __init__, update (defines orbital movement), display (renders star body and glow), check_hover.

Encapsulation
HerdingBreedStar	
A specialized class for dog breeds in the "Herding Group."


Methods: Inherits from BreedStar but overrides its __init__ (for faster movement) and display (to add unique connecting lines and a yellow ring).

Inheritance (Extends BreedStar)
Constellation	
A manager class that groups all stars belonging to a single AKC group.


Attribute: self.stars (a list of BreedStar objects).

Composition (A Constellation has many BreedStar objects)

Export to Sheets

mehta_data_art.py (Main Entry Point)
This script manages data handling, setup, and the main Pygame loop:

load_breeds(filename): Handles file reading, parsing the CSV data, and critically, correctly maps the blank header column to the key 'breed' to ensure data integrity.

create_stars(breeds, width, height): The factory function that instantiates the BreedStar or HerdingBreedStar objects based on the data and sets their initial positions.

main(): Initializes Pygame, loads data, runs the continuous game loop (handling updates and drawing), and manages user events (hover, keyboard input).

3. Usage and Interaction
Prerequisites
You must have Python and the Pygame library installed:

Bash

pip install pygame
Files Required
mehta_data_art.py

visual_objects.py

akc-data-20.csv

Execution
Ensure all three files are in the same directory and run the main script:

Bash

python mehta_data_art.py
Interactive Features
Hover: Placing the mouse cursor over a star displays the breed name and detailed, mapped attribute values.

H Key: Toggles the display of the data mapping legend (Help screen).

ESC Key: Closes the visualization window and exits the program.

This project was completed for the final lab requirement, demonstrating proficiency in data integration, OOP design, and creative visualization.