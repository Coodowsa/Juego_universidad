import pygame, sys
from pathlib import Path
from SETTINGS import *
from LEVEL import Nivel
from DIALOGO import Dialogo
from CINEMATICA import Cinematica
from PELEA import Pelea

BASE_DIR = Path(__file__).resolve().parent.parent
MUSICA_PELEA = BASE_DIR / 'musica' / 'Cursed to be Queen.wav'


class Juego:
    def __init__(self):

        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO,ALTO))
        pygame.display.set_caption("Mirror Soul")

        #Para los FPS self.clock
        self.clock = pygame.time.Clock()

        self.nivel = Nivel()

        # Estados: 'mapa' -> 'dialogo' -> 'cinematica' -> 'pelea'
        self.estado = 'mapa'
        self.dialogo = None
        self.cinematica = None
        self.pelea = None
        self.fondo = None


    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if self.estado == 'dialogo':
                    self.dialogo.evento(event)
                elif self.estado == 'cinematica':
                    self.cinematica.evento(event)
                elif self.estado == 'pelea':
                    self.pelea.evento(event)

            self.pantalla.fill('black')

            if self.estado == 'mapa':
                self.nivel.run()
                if self.nivel.hay_disparo():
                    self.fondo = self.pantalla.copy()  # congela el mapa (jugador estático)
                    self.dialogo = Dialogo(DIALOGO_INTRO)
                    self.estado = 'dialogo'

            elif self.estado == 'dialogo':
                self.pantalla.blit(self.fondo, (0, 0))
                self.dialogo.dibujar()
                if self.dialogo.terminado:
                    self.cinematica = Cinematica()
                    self.estado = 'cinematica'

            elif self.estado == 'cinematica':
                self.cinematica.dibujar()
                if self.cinematica.terminada:
                    self.pelea = Pelea(self.pantalla)
                    pygame.mixer.music.load(MUSICA_PELEA)
                    pygame.mixer.music.play(-1)
                    self.estado = 'pelea'

            elif self.estado == 'pelea':
                self.pelea.dibujar()

            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == '__main__':
    game = Juego()
    game.run()
