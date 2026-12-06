import pygame, sys
from SETTINGS import *
from LEVEL import Nivel


class Juego:
    def __init__(self):

        
        
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO,ALTO))
        pygame.display.set_caption("Mirror Soul")

        #Para los FPS self.clock
        self.clock = pygame.time.Clock()

        self.nivel = Nivel()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.pantalla.fill('black')
            self.nivel.run()
            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == '__main__':
    game = Juego()
    game.run()
