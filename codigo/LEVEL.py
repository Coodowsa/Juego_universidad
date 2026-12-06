import pygame
from pathlib import Path
from SETTINGS import *
from PLATAFORMA import Plataforma
from ENEMY import Enemigo
from PLAYER import Jugador
from SUPPORT import *

BASE_DIR = Path(__file__).resolve().parent.parent

class Nivel:
    def __init__(self):

        #Mostrar superficie 
        self.mostrar_superficie = pygame.display.get_surface()
        self.ground_layout = import_csv_layout(BASE_DIR / 'map' / 'map_GROUND.csv')
        map_width = max(len(row) for row in self.ground_layout) * TILESIZE
        map_height = len(self.ground_layout) * TILESIZE

        #Añadir los sprites más adelante
        self.visible_sprite = self.YSortCameraGroup(map_width, map_height)
        self.obstaculos_sprites = pygame.sprite.Group()

        self.disparadores = pygame.sprite.Group()

        #Sprites
        self.crear_mapa()

         #Zona invisible (columna completa del mapa) que activa el diálogo
        self.zona_disparo = pygame.Rect(COL_DISPARO * TILESIZE, 0, TILESIZE, map_height)

    #Enumerar, contexto -> x = 64 pxls
    def crear_mapa(self):
        collision_positions = set()
        for map_name in (
            'map_LIMITES.csv',
            'map_PLANTS AND ROCKS.csv',
            'map_PLANTS UP.csv',
        ):
            layout = import_csv_layout(BASE_DIR / 'map' / map_name)
            for row_index, row in enumerate(layout):
                for col_index, tile in enumerate(row):
                    if tile != '-1':
                        collision_positions.add((col_index * TILESIZE, row_index * TILESIZE))

        for position in sorted(collision_positions, key=lambda pos: (pos[1], pos[0])):
            Plataforma(position, [self.visible_sprite, self.obstaculos_sprites], 'invisible')

        for row_index, row in enumerate(WORLD_MAP):
            for col_index, marker in enumerate(row):
                position = (col_index * TILESIZE, row_index * TILESIZE)
                if marker == 'p':
                    self.jugador = Jugador(
                        position, [self.visible_sprite], self.obstaculos_sprites
                    )
                
                elif marker == 'e':
                    self.enemigo = Enemigo(position, [self.visible_sprite])

    def hay_disparo(self):
        #True cuando el jugador toca la columna de activación
        return self.zona_disparo.colliderect(self.jugador.hitbox)

    def run(self):
        #Actualiza y dibuja el juego
        self.visible_sprite.custom_draw(self.jugador)
        self.visible_sprite.update()

    class YSortCameraGroup(pygame.sprite.Group):
        
        def __init__(self, map_width, map_height):
            super().__init__()
            self.display_surface = pygame.display.get_surface()
            self.half_width = self.display_surface.get_size()[0] // 2
            self.half_height = self.display_surface.get_size()[1] // 2
            self.offset = pygame.math.Vector2()

            self.map_width = map_width
            self.map_height = map_height
            floor_image = pygame.image.load(BASE_DIR / 'tilemap' / 'Floor.png').convert()
            self.floor = pygame.transform.scale(floor_image, (self.map_width, self.map_height))
            trees_below_image = pygame.image.load(
                BASE_DIR / 'tilemap' / 'arboles_abajo.png'
            ).convert_alpha()
            self.arboles_abajo = pygame.transform.scale(
                trees_below_image, (self.map_width, self.map_height)
            )
            trees_above_image = pygame.image.load(
                BASE_DIR / 'tilemap' / 'arboles_arriba.png'
            ).convert_alpha()
            self.arboles_arriba = pygame.transform.scale(
                trees_above_image, (self.map_width, self.map_height)
            )

        def custom_draw(self,player):

            #Centrar la cámara en el jugador
            self.offset.x = max(0, min(
                player.rect.centerx - self.half_width,
                self.map_width - self.display_surface.get_width()))
            self.offset.y = max(0, min(
                player.rect.centery - self.half_height,
                self.map_height - self.display_surface.get_height()))

            floor_offset_pos = (-int(self.offset.x), -int(self.offset.y))
            self.display_surface.blit(self.floor, floor_offset_pos)
            self.display_surface.blit(self.arboles_arriba, floor_offset_pos)

            #por sprite en self.sprites():
            for sprite in sorted(self.sprites(), key = lambda sprite: sprite.rect.centery):
                offset_pos = sprite.rect.topleft - self.offset
                self.display_surface.blit(sprite.image,offset_pos)

            self.display_surface.blit(self.arboles_abajo, floor_offset_pos)