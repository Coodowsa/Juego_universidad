import pygame
from pathlib import Path
from SETTINGS import *
from SUPPORT import import_folder

BASE_DIR = Path(__file__).resolve().parent.parent

class Jugador(pygame.sprite.Sprite):
    def __init__(self, pos, groups,obstaculos_sprites):
        super().__init__(groups)
        self.obstaculos_sprites = obstaculos_sprites

        self.importar_imagenes_jugador()
        self.facing = 'down'
        self.status = 'down_idle'
        self.frame_index = 0
        self.animation_speed = 0.15
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-60,-90) #Inflar el rectángulo de colisión, para que sea más pequeño

        #Concede la y/x en factor 0
        self.direction = pygame.math.Vector2()
        self.velocidad = 5

    def importar_imagenes_jugador(self):
        character_path = BASE_DIR / 'graficos' / 'player'
        self.animations = {'down': [], 'left': [], 'right': [], 'up': [],
                'down_idle': [], 'left_idle': [], 'right_idle': [], 'up_idle': [],}
        for animation in self.animations.keys():
            full_ = character_path / animation
            self.animations[animation] = import_folder(full_)

    def input(self):

        #Permite menores errores al presionar teclas
        keys = pygame.key.get_pressed()

        if keys[pygame.K_UP]:
            self.direction.y = -1
        elif keys[pygame.K_DOWN]:
            self.direction.y = 1
        else:
            self.direction.y = 0
        if keys[pygame.K_RIGHT]:
            self.direction.x = 1    
        elif keys[pygame.K_LEFT]:
            self.direction.x = -1
        else:
            self.direction.x = 0

    def movimiento(self,velocidad):
        #Trigonometricamente más rápido cuando va en diagonal
        #self.rect.center += self.direction * velocidad

        #Ahora se normalizó el vector
        if self.direction.magnitude() != 0:
            self.direction = self.direction.normalize()
        
        self.hitbox.x += self.direction.x * velocidad
        self.colisiones('horizontal')
        self.hitbox.y += self.direction.y * velocidad
        self.colisiones('vertical') 
        self.rect.center = self.hitbox.center

    def colisiones(self,direccion):
        if direccion == 'horizontal':
            for sprite in self.obstaculos_sprites:
                if sprite.hitbox.colliderect(self.hitbox):
                    if self.direction.x > 0: #Derecha
                        self.hitbox.right = sprite.hitbox.left
                    if self.direction.x < 0: #Izquierda
                        self.hitbox.left = sprite.hitbox.right


        if direccion == 'vertical':
            for sprite in self.obstaculos_sprites:
                if sprite.hitbox.colliderect(self.hitbox):
                    if self.direction.y > 0: #arriba
                        self.hitbox.bottom = sprite.hitbox.top
                    if self.direction.y < 0: #abajo
                        self.hitbox.top = sprite.hitbox.bottom

    def animar(self):
        if self.direction.magnitude_squared() != 0:
            if abs(self.direction.x) > abs(self.direction.y):
                self.facing = 'right' if self.direction.x > 0 else 'left'
            elif self.direction.y != 0:
                self.facing = 'down' if self.direction.y > 0 else 'up'
            status = self.facing
        else:
            status = f'{self.facing}_idle'

        if status != self.status:
            self.status = status
            self.frame_index = 0

        frames = self.animations[self.status]
        self.frame_index = (self.frame_index + self.animation_speed) % len(frames)
        self.image = frames[int(self.frame_index)]

    def update(self):
        self.input()
        self.movimiento(self.velocidad)
        self.animar()
