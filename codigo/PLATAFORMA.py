import pygame
from pathlib import Path
from SETTINGS import *

BASE_DIR = Path(__file__).resolve().parent.parent

class Plataforma(pygame.sprite.Sprite):
    def __init__(self, pos, groups, sprite_type, surface = pygame.Surface((TILESIZE, TILESIZE))):
        super().__init__(groups)
        self.sprite_type = sprite_type
        if sprite_type == 'invisible':
            self.image = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        else:
            self.image = surface
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.copy()