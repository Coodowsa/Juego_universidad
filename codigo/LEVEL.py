import pygame
from SETTINGS import *
from PLATAFORMA import Plataforma
from PLAYER import Jugador

class Nivel:
    def __init__(self):

        #Mostrar superficie 
        self.mostrar_superficie = pygame.display.get_surface()

        #Añadir los sprites más adelante
        self.visible_sprite = pygame.sprite.Group()
        self.obstaculos_sprites = pygame.sprite.Group()

        #Sprites
        self.crear_mapa()

    #Enumerar, contexto -> x = 64 pxls
    def crear_mapa(self):
        for row_index,row in enumerate(WORLD_MAP):
            for col_index, col in enumerate(row):
                x = col_index * TILESIZE
                y = row_index * TILESIZE
                if col  == 'x':
                    Plataforma((x,y), [self.visible_sprite,self.obstaculos_sprites])
                if col == 'p':
                    self.jugador = Jugador((x,y), [self.visible_sprite], self.obstaculos_sprites)

    def run(self):
        #Actualiza y dibuja el juego
        self.visible_sprite.draw(self.mostrar_superficie)
        self.visible_sprite.update()