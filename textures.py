import pygame
class Textures:
    def __init__(self):
        self.tex_wall = pygame.image.load('assets/wall.png').convert()
        self.tex_floor = pygame.image.load("assets/floor.png").convert()
        self.tex_ceiling = pygame.image.load("assets/ceiling.png").convert()
        self.tex_exit = pygame.image.load("assets/exit.png").convert()