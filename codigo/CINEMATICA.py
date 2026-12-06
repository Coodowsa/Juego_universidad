import pygame
from pathlib import Path
from SETTINGS import *

BASE_DIR = Path(__file__).resolve().parent.parent


class Cinematica:
    """Muestra las imágenes de graficos/intro/ en orden.
    Nómbralas con ceros: intro_01.png, intro_02.png ... intro_25.png
    Si la carpeta no existe o está vacía, termina de inmediato."""

    def __init__(self, carpeta='graficos/intro'):
        self.imagenes = []
        base = BASE_DIR / carpeta
        if base.exists():
            for ruta in sorted(base.glob('*.png')):
                img = pygame.image.load(ruta).convert()
                self.imagenes.append(pygame.transform.scale(img, (ANCHO, ALTO)))
        self.indice = 0
        self.terminada = len(self.imagenes) == 0
        self.pantalla = pygame.display.get_surface()
        self.fuente = pygame.font.Font(None, 28)

    def evento(self, event):
        if self.terminada:
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z, pygame.K_RIGHT):
                self.indice += 1
            elif event.key == pygame.K_ESCAPE:  # saltar
                self.terminada = True
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.indice += 1
        if self.indice >= len(self.imagenes):
            self.terminada = True

    def dibujar(self):
        if self.terminada:
            return
        self.pantalla.blit(self.imagenes[self.indice], (0, 0))
        texto = self.fuente.render('ESC: saltar', True, 'white')
        self.pantalla.blit(texto, (ANCHO - 140, ALTO - 40))