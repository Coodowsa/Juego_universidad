import pygame
from SETTINGS import *


class Dialogo:
    """Burbuja de texto con efecto máquina de escribir.
    lineas = [(nombre, texto), ...]
    Controles: Z / Enter / Espacio / clic = avanzar, ESC = saltar todo."""

    def __init__(self, lineas, velocidad=40):
        self.lineas = lineas
        self.velocidad = velocidad  # caracteres por segundo
        self.indice = 0
        self.inicio = pygame.time.get_ticks()
        self.terminado = False
        self.pantalla = pygame.display.get_surface()
        self.fuente = pygame.font.Font(None, 32)
        self.fuente_nombre = pygame.font.Font(None, 28)

    def _visibles(self):
        return int((pygame.time.get_ticks() - self.inicio) / 1000 * self.velocidad)

    def _completo(self):
        return self._visibles() >= len(self.lineas[self.indice][1])

    def evento(self, event):
        if self.terminado:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.terminado = True
            return
        avanza = (
            event.type == pygame.KEYDOWN
            and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z)
        ) or event.type == pygame.MOUSEBUTTONDOWN
        if not avanza:
            return
        if not self._completo():  # primer toque: mostrar todo el texto
            self.inicio = pygame.time.get_ticks() - 100000
        else:  # segundo toque: siguiente línea
            self.indice += 1
            if self.indice >= len(self.lineas):
                self.terminado = True
            else:
                self.inicio = pygame.time.get_ticks()

    def _ajustar(self, texto, ancho):
        lineas, actual = [], ''
        for palabra in texto.split(' '):
            prueba = (actual + ' ' + palabra).strip()
            if self.fuente.size(prueba)[0] <= ancho:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
        return lineas

    def dibujar(self):
        if self.terminado:
            return
        nombre, texto = self.lineas[self.indice]
        caja = pygame.Rect(40, ALTO - 190, ANCHO - 80, 150)
        pygame.draw.rect(self.pantalla, 'white', caja, border_radius=16)
        pygame.draw.rect(self.pantalla, 'black', caja, 4, border_radius=16)

        # etiqueta con el nombre
        etiqueta = self.fuente_nombre.render(nombre, True, 'white')
        fondo = pygame.Rect(caja.x + 20, caja.y - 18, etiqueta.get_width() + 24, 34)
        pygame.draw.rect(self.pantalla, 'black', fondo, border_radius=10)
        self.pantalla.blit(etiqueta, (fondo.x + 12, fondo.y + 7))

        # texto con efecto máquina de escribir
        restante = self._visibles()
        y = caja.y + 28
        for linea in self._ajustar(texto, caja.width - 40):
            parte = linea[:max(restante, 0)]
            restante -= len(linea) + 1
            self.pantalla.blit(self.fuente.render(parte, True, 'black'), (caja.x + 20, y))
            y += 34

        # triangulito parpadeante cuando la línea terminó
        if self._completo() and (pygame.time.get_ticks() // 400) % 2:
            x, y = caja.right - 36, caja.bottom - 28
            pygame.draw.polygon(self.pantalla, 'black', [(x, y), (x + 16, y), (x + 8, y + 12)])