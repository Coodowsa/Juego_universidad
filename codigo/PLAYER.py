import pygame
from SETTINGS import *

class Jugador(pygame.sprite.Sprite):
    def __init__(self, pos, groups,obstaculos_sprites):
        super().__init__(groups)
        self.obstaculos_sprites = obstaculos_sprites

        self.image = pygame.image.load('graficos/test/player.png').convert_alpha()
        self.rect = self.image.get_rect(topleft=pos)
        
        #Concede la y/x en factor 0
        self.direction = pygame.math.Vector2()
        self.velocidad = 5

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
        
        self.rect.x += self.direction.x * velocidad
        self.colisiones('horizontal')
        self.rect.y += self.direction.y * velocidad
        self.colisiones('vertical') 

    def colisiones(self,direccion):
        if direccion == 'horizontal':
            for sprite in self.obstaculos_sprites:
                if sprite.rect.colliderect(self.rect):
                    if self.direction.x > 0: #Derecha
                        self.rect.right = sprite.rect.left
                    if self.direction.x < 0: #Izquierda
                        self.rect.left = sprite.rect.right


        if direccion == 'vertical':
            for sprite in self.obstaculos_sprites:
                if sprite.rect.colliderect(self.rect):
                    if self.direction.y > 0: #arriba
                        self.rect.bottom = sprite.rect.top
                    if self.direction.y < 0: #abajo
                        self.rect.top = sprite.rect.bottom
    def update(self):
        self.input()
        self.movimiento(self.velocidad)
