import pygame
from SETTINGS import *
from PLATAFORMA import Plataforma
from PLAYER import Jugador

class Nivel:
    def __init__(self):

        #Mostrar superficie 
        self.mostrar_superficie = pygame.display.get_surface()

        #Añadir los sprites más adelante
        self.visible_sprite = self.YSortCameraGroup()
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
        self.visible_sprite.custom_draw(self.jugador)
        self.visible_sprite.update()

    class YSortCameraGroup(pygame.sprite.Group):
        
        def __init__(self):
            super().__init__()
            self.display_surface = pygame.display.get_surface()
            self.half_width = self.display_surface.get_size()[0] // 2
            self.half_height = self.display_surface.get_size()[1] // 2
            self.offset = pygame.math.Vector2()
            self.map_width = max(len(row) for row in WORLD_MAP) * TILESIZE
            self.map_height = len(WORLD_MAP) * TILESIZE

        def custom_draw(self,player):

            #Centrar la cámara en el jugador
            self.offset.x = max(
                0,
                min(player.rect.centerx - self.half_width,
                    self.map_width - self.display_surface.get_width())
            )
            self.offset.y = max(
                0,
                min(player.rect.centery - self.half_height,
                    self.map_height - self.display_surface.get_height())
            )

            #for sprite in self.sprites():
            for sprite in sorted(self.sprites(), key = lambda sprite: sprite.rect.centery):
                offset_rect = sprite.rect.topleft - self.offset
                self.display_surface.blit(sprite.image,offset_rect)