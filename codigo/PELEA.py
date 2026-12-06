from pathlib import Path
import pygame
from SETTINGS import ANCHO, ALTO

BASE_DIR = Path(__file__).resolve().parent.parent
FLASH_INTERVAL_MS = 120
FLASH_COUNT = 2
ESCALA_ENEMIGO_PELEA = 1.5
VELOCIDAD_ALMA = 4
DURACION_MEDIDOR_MS = 900
DURACION_IMPACTO_MS = 700
DURACION_DEFENSA_MS = 7000
INTERVALO_BALA_MS = 250
DANO_MAXIMO = 30
DANO_BALA = 10
MULTIPLICADOR_GUARDIA = 1 / 3
VELOCIDAD_BALA = 200
CANTIDAD_POCIONES = 3
CURACION_POCION = 20


class Bala(pygame.sprite.Sprite):
    def __init__(self, imagen, centro, direccion):
        super().__init__()
        self.image = imagen
        self.rect = self.image.get_rect(center=centro)
        self.mask = pygame.mask.from_surface(self.image)
        self.posicion = pygame.math.Vector2(centro)
        vector_direccion = pygame.math.Vector2(direccion)
        if vector_direccion.length_squared() == 0:
            vector_direccion = pygame.math.Vector2(1, 0)
        self.velocidad = vector_direccion.normalize() * VELOCIDAD_BALA

    def actualizar(self, delta):
        self.posicion += self.velocidad * delta
        self.rect.center = round(self.posicion.x), round(self.posicion.y)


class Pelea:
    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.inicio = pygame.time.get_ticks()
        self.seleccion = 0
        fight_path = BASE_DIR / 'graficos' / 'fight'
        self.botones = [
            pygame.image.load(fight_path / name).convert_alpha()
            for name in ('fight.png', 'act.png', 'item.png', 'guard.png')
        ]
        self.cuadro = pygame.image.load(fight_path / 'cuadro.png').convert_alpha()
        self.fondo_cuadro = pygame.image.load(
            fight_path / 'fondo_cuadro.png'
        ).convert_alpha()
        self.medidor_ataque = pygame.image.load(
            fight_path / 'attack.png'
        ).convert_alpha()
        self.imagen_bala = pygame.image.load(
            fight_path / 'bala.png'
        ).convert_alpha()
        efecto_dano = pygame.image.load(
            fight_path / 'daño.png'
        ).convert_alpha()
        self.fondo_fight = pygame.image.load(
            fight_path / 'fondo_fight.png'
        ).convert_alpha()
        enemy_path = BASE_DIR / 'graficos' / 'enemy'
        enemy_image = pygame.image.load(
            enemy_path / 'enemy_fight.png'
        ).convert_alpha()
        self.enemy_fight = pygame.transform.scale(
            enemy_image,
            (
                round(enemy_image.get_width() * ESCALA_ENEMIGO_PELEA),
                round(enemy_image.get_height() * ESCALA_ENEMIGO_PELEA),
            ),
        )
        self.efecto_dano = pygame.transform.scale(
            efecto_dano,
            (
                round(self.enemy_fight.get_width() * 1.2),
                round(self.enemy_fight.get_width() * 1.2),
            ),
        )
        self.book_1 = pygame.image.load(enemy_path / 'book_1.png').convert_alpha()
        self.book_2 = pygame.image.load(enemy_path / 'book_2.png').convert_alpha()
        soul_image = pygame.image.load(
            BASE_DIR / 'graficos' / 'player' / 'soul' / 'soul.png'
        ).convert_alpha()
        self.alma = soul_image.subsurface(soul_image.get_bounding_rect()).copy()
        separacion = 20
        ancho_total = sum(image.get_width() for image in self.botones)
        ancho_total += separacion * (len(self.botones) - 1)
        x = (ANCHO - ancho_total) // 2
        self.rectangulos_botones = []
        for image in self.botones:
            rect = image.get_rect(
                midleft=(x, ALTO - 35 - image.get_height() // 2)
            )
            self.rectangulos_botones.append(rect)
            x = rect.right + separacion
        self.rectangulo_cuadro = self.cuadro.get_rect(
            center=(ANCHO // 2, ALTO // 1.8)
        )
        self.rectangulo_fondo_cuadro = self.fondo_cuadro.get_rect(
            center=self.rectangulo_cuadro.center
        )
        self.area_alma = self.rectangulo_fondo_cuadro.inflate(-24, -24)
        self.rectangulo_alma = self.alma.get_rect(center=self.area_alma.center)
        escala_medidor = min(
            self.area_alma.width / self.medidor_ataque.get_width(),
            self.area_alma.height / self.medidor_ataque.get_height(),
        )
        tamano_medidor = (
            round(self.medidor_ataque.get_width() * escala_medidor),
            round(self.medidor_ataque.get_height() * escala_medidor),
        )
        self.medidor_ataque = pygame.transform.smoothscale(
            self.medidor_ataque, tamano_medidor
        )
        self.rectangulo_medidor = self.medidor_ataque.get_rect(
            center=self.area_alma.center
        )
        self.rectangulo_barra_mago = pygame.Rect(
            self.area_alma.centerx - 110,
            self.area_alma.centery + 15,
            220,
            18,
        )
        self.fuente_objetivo = pygame.font.Font(None, 30)
        self.fuente_item = pygame.font.Font(None, 28)
        self.fuente_item_pequena = pygame.font.Font(None, 22)
        self.fuente_info = pygame.font.Font(None, 25)
        self.fuente_victoria = pygame.font.Font(None, 72)
        self.alma_sprite = pygame.sprite.Sprite()
        self.alma_sprite.image = self.alma
        self.alma_sprite.rect = self.rectangulo_alma
        self.alma_sprite.mask = pygame.mask.from_surface(self.alma)
        self.alma_activa = False
        self.guardia_activa = False
        self.opcion_elegida = None
        self.estado_accion = 'menu'
        self.inicio_medidor = 0
        self.inicio_impacto = 0
        self.inicio_defensa = 0
        self.proxima_bala = 0
        self.ultima_actualizacion_balas = 0
        self.disparos_creados = 0
        self.balas = pygame.sprite.Group()
        self.ultimo_dano = 0
        self.separacion_enemigo_cuadro = 8
        self.separacion_libros_enemigo = 20
        self.rectangulo_enemigo = self.enemy_fight.get_rect(
            midbottom=(
                self.rectangulo_cuadro.centerx,
                self.rectangulo_cuadro.top - self.separacion_enemigo_cuadro,
            )
        )
        self.rectangulo_fondo_fight = self.fondo_fight.get_rect(
            center=(ANCHO // 2, self.rectangulo_enemigo.centery)
        )
        self.rectangulo_book_1 = self.book_1.get_rect(
            midright=(
                self.rectangulo_enemigo.left - self.separacion_libros_enemigo,
                self.rectangulo_enemigo.centery,
            )
        )
        self.rectangulo_book_2 = self.book_2.get_rect(
            midleft=(
                self.rectangulo_enemigo.right + self.separacion_libros_enemigo,
                self.rectangulo_enemigo.centery,
            )
        )
        self.vida_maxima = 90
        self.vida = 90
        self.pociones_disponibles = CANTIDAD_POCIONES
        self.seleccion_pocion = 0
        self.mensaje_item = ''
        self.vida_mago_maxima = 120
        self.vida_mago = 120
        self.rectangulo_hp = pygame.Rect(
            ANCHO // 2 - 150, self.rectangulo_cuadro.bottom + 14, 300, 24
        )
        self.fuente_hp = pygame.font.Font(None, 24)

    def _parpadeando(self):
        duracion = FLASH_INTERVAL_MS * FLASH_COUNT * 2
        return pygame.time.get_ticks() - self.inicio < duracion

    def evento(self, event):
        if self._parpadeando() or event.type != pygame.KEYDOWN:
            return
        confirmar = event.key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
            pygame.K_z,
        )
        if self.estado_accion == 'alma':
            if event.key == pygame.K_ESCAPE:
                self.alma_activa = False
                self.opcion_elegida = None
                self.estado_accion = 'menu'
            return
        if self.estado_accion == 'inventario':
            if event.key == pygame.K_ESCAPE:
                self.estado_accion = 'menu'
            elif event.key in (pygame.K_LEFT, pygame.K_UP):
                if self.pociones_disponibles:
                    self.seleccion_pocion = (
                        self.seleccion_pocion - 1
                    ) % self.pociones_disponibles
            elif event.key in (pygame.K_RIGHT, pygame.K_DOWN):
                if self.pociones_disponibles:
                    self.seleccion_pocion = (
                        self.seleccion_pocion + 1
                    ) % self.pociones_disponibles
            elif confirmar:
                self.usar_pocion()
            return
        if self.estado_accion == 'info_villano':
            if confirmar:
                self.iniciar_defensa(pygame.time.get_ticks())
            return
        if self.estado_accion == 'menu':
            if event.key in (pygame.K_LEFT, pygame.K_UP):
                self.seleccion = (self.seleccion - 1) % len(self.botones)
            elif event.key in (pygame.K_RIGHT, pygame.K_DOWN):
                self.seleccion = (self.seleccion + 1) % len(self.botones)
            elif confirmar:
                self.opcion_elegida = self.seleccion
                if self.seleccion == 0:
                    self.estado_accion = 'objetivo'
                elif self.seleccion == 1:
                    self.estado_accion = 'info_villano'
                elif self.seleccion == 2:
                    self.estado_accion = 'inventario'
                    self.seleccion_pocion = 0
                    self.mensaje_item = ''
                elif self.seleccion == len(self.botones) - 1:
                    self.iniciar_defensa(
                        pygame.time.get_ticks(), guardia=True
                    )
                else:
                    self.estado_accion = 'alma'
                    self.alma_activa = True
                    self.rectangulo_alma.center = self.area_alma.center
            return
        if self.estado_accion == 'objetivo':
            if event.key == pygame.K_ESCAPE:
                self.estado_accion = 'menu'
            elif confirmar:
                self.estado_accion = 'medidor'
                self.inicio_medidor = pygame.time.get_ticks()
            return
        if self.estado_accion == 'medidor':
            if event.key == pygame.K_ESCAPE:
                self.estado_accion = 'objetivo'
            elif confirmar:
                self.resolver_ataque(pygame.time.get_ticks())

    def usar_pocion(self):
        if self.pociones_disponibles == 0:
            self.mensaje_item = 'No quedan pociones'
            return
        if self.vida >= self.vida_maxima:
            self.mensaje_item = 'La salud ya esta completa'
            return
        curacion = min(CURACION_POCION, self.vida_maxima - self.vida)
        self.vida += curacion
        self.pociones_disponibles -= 1
        self.mensaje_item = ''
        self.iniciar_defensa(pygame.time.get_ticks())

    def posicion_linea_ataque(self, ahora):
        margen = round(self.rectangulo_medidor.width * 0.08)
        izquierda = self.rectangulo_medidor.left + margen
        derecha = self.rectangulo_medidor.right - margen
        progreso = min(
            (ahora - self.inicio_medidor) / DURACION_MEDIDOR_MS,
            1.0,
        )
        return round(derecha - (derecha - izquierda) * progreso)

    def resolver_ataque(self, ahora):
        x_linea = self.posicion_linea_ataque(ahora)
        margen = round(self.rectangulo_medidor.width * 0.08)
        izquierda = self.rectangulo_medidor.left + margen
        derecha = self.rectangulo_medidor.right - margen
        centro = (izquierda + derecha) / 2
        distancia_maxima = (derecha - izquierda) / 2
        precision = max(0, 1 - abs(x_linea - centro) / distancia_maxima)
        self.ultimo_dano = round(DANO_MAXIMO * precision)
        self.vida_mago = max(0, self.vida_mago - self.ultimo_dano)
        self.estado_accion = 'impacto'
        self.inicio_impacto = ahora

    def iniciar_defensa(self, ahora, guardia=False):
        self.estado_accion = 'defensa'
        self.alma_activa = True
        self.guardia_activa = guardia
        self.rectangulo_alma.center = self.area_alma.center
        self.balas.empty()
        self.inicio_defensa = ahora
        self.proxima_bala = ahora + INTERVALO_BALA_MS // 2
        self.ultima_actualizacion_balas = ahora
        self.disparos_creados = 0

    def crear_bala(self):
        area = self.area_alma
        margen = max(self.imagen_bala.get_size()) // 2 + 2
        izquierda = area.left + margen
        derecha = area.right - margen
        arriba = area.top + margen
        abajo = area.bottom - margen
        carril = (0.3, 0.7)[(self.disparos_creados // 4) % 2]
        lado = self.disparos_creados % 4
        if lado == 0:
            centro = izquierda, round(area.top + area.height * carril)
            direccion = (1, 0)
        elif lado == 1:
            centro = round(area.left + area.width * (1 - carril)), arriba
            direccion = (0, 1)
        elif lado == 2:
            centro = derecha, round(area.top + area.height * (1 - carril))
            direccion = (-1, 0)
        else:
            centro = round(area.left + area.width * carril), abajo
            direccion = (0, -1)
        patron_dirigido = (self.disparos_creados // 4) % 2 == 1
        if patron_dirigido:
            objetivo = pygame.math.Vector2(self.rectangulo_alma.center)
            direccion = objetivo - pygame.math.Vector2(centro)
        self.balas.add(Bala(self.imagen_bala, centro, direccion))
        self.disparos_creados += 1

    def actualizar_defensa(self, ahora):
        delta = min(
            max(ahora - self.ultima_actualizacion_balas, 0) / 1000,
            0.05,
        )
        self.ultima_actualizacion_balas = ahora
        while (
            self.proxima_bala <= ahora
            and self.proxima_bala < self.inicio_defensa + DURACION_DEFENSA_MS
        ):
            self.crear_bala()
            self.proxima_bala += INTERVALO_BALA_MS
        for bala in list(self.balas):
            bala.actualizar(delta)
            if not self.area_alma.contains(bala.rect):
                bala.kill()
            elif self.colisiona_con_ataque(bala):
                dano = DANO_BALA
                if self.guardia_activa:
                    dano = round(dano * MULTIPLICADOR_GUARDIA)
                self.vida = max(0, self.vida - dano)
                bala.kill()

    def finalizar_defensa(self):
        self.balas.empty()
        self.estado_accion = 'menu'
        self.alma_activa = False
        self.guardia_activa = False
        self.opcion_elegida = None

    def colisiona_con_ataque(self, ataque):
        if not self.alma_activa:
            return False
        return pygame.sprite.collide_mask(self.alma_sprite, ataque) is not None

    def actualizar_alma(self):
        if not self.alma_activa:
            return
        teclas = pygame.key.get_pressed()
        direccion = pygame.math.Vector2(
            int(teclas[pygame.K_RIGHT]) - int(teclas[pygame.K_LEFT]),
            int(teclas[pygame.K_DOWN]) - int(teclas[pygame.K_UP]),
        )
        if direccion.length_squared() == 0:
            return
        direccion.normalize_ip()
        self.rectangulo_alma.move_ip(
            round(direccion.x * VELOCIDAD_ALMA),
            round(direccion.y * VELOCIDAD_ALMA),
        )
        self.rectangulo_alma.clamp_ip(self.area_alma)

    def dibujar(self):
        transcurrido = pygame.time.get_ticks() - self.inicio
        duracion = FLASH_INTERVAL_MS * FLASH_COUNT * 2
        if transcurrido < duracion:
            fase = transcurrido // FLASH_INTERVAL_MS
            color = 'black' if fase % 2 == 0 else 'white'
            self.pantalla.fill(color)
            return

        ahora = pygame.time.get_ticks()
        if (
            self.estado_accion == 'impacto'
            and ahora - self.inicio_impacto >= DURACION_IMPACTO_MS
        ):
            if self.vida_mago > 0:
                self.iniciar_defensa(ahora)
            else:
                self.estado_accion = 'victoria'
        if self.vida <= 0:
            self.estado_accion = 'derrota'
        if self.estado_accion == 'derrota':
            self.pantalla.fill('black')
            mensaje = self.fuente_victoria.render(
                'PERDISTE', True, 'white'
            )
            self.pantalla.blit(
                mensaje,
                mensaje.get_rect(center=(ANCHO // 2, ALTO // 2)),
            )
            return
        if self.estado_accion == 'victoria':
            self.pantalla.fill('black')
            mensaje = self.fuente_victoria.render(
                '¡GANASTE!', True, 'white'
            )
            self.pantalla.blit(
                mensaje,
                mensaje.get_rect(center=(ANCHO // 2, ALTO // 2)),
            )
            return
        if self.estado_accion == 'defensa':
            if ahora - self.inicio_defensa >= DURACION_DEFENSA_MS:
                self.finalizar_defensa()
            else:
                self.actualizar_defensa(ahora)

        self.pantalla.fill('black')
        self.pantalla.blit(self.fondo_fight, self.rectangulo_fondo_fight)
        self.pantalla.blit(self.enemy_fight, self.rectangulo_enemigo)
        self.pantalla.blit(self.book_1, self.rectangulo_book_1)
        self.pantalla.blit(self.book_2, self.rectangulo_book_2)
        if self.estado_accion == 'impacto':
            self.pantalla.blit(
                self.efecto_dano,
                self.efecto_dano.get_rect(center=self.rectangulo_enemigo.center),
            )
        self.pantalla.blit(self.fondo_cuadro, self.rectangulo_fondo_cuadro)
        if self.estado_accion in ('alma', 'defensa'):
            self.actualizar_alma()
            self.pantalla.blit(self.alma, self.rectangulo_alma)
            if self.estado_accion == 'defensa':
                self.balas.draw(self.pantalla)
        elif self.estado_accion in ('objetivo', 'impacto'):
            self.dibujar_objetivo()
        elif self.estado_accion == 'medidor':
            self.pantalla.blit(
                self.medidor_ataque, self.rectangulo_medidor
            )
            x_linea = self.posicion_linea_ataque(ahora)
            pygame.draw.line(
                self.pantalla,
                (255, 235, 0),
                (x_linea, self.rectangulo_medidor.centery - 45),
                (x_linea, self.rectangulo_medidor.centery + 45),
                4,
            )
        elif self.estado_accion == 'inventario':
            self.dibujar_inventario()
        elif self.estado_accion == 'info_villano':
            self.dibujar_info_villano()
        self.pantalla.blit(self.cuadro, self.rectangulo_cuadro)
        pygame.draw.rect(self.pantalla, (75, 20, 20), self.rectangulo_hp)
        ancho_vida = round(
            self.rectangulo_hp.width * self.vida / self.vida_maxima
        )
        pygame.draw.rect(
            self.pantalla,
            (60, 200, 80),
            (self.rectangulo_hp.x, self.rectangulo_hp.y, ancho_vida, self.rectangulo_hp.height),
        )
        pygame.draw.rect(self.pantalla, 'white', self.rectangulo_hp, width=2)
        etiqueta_hp = self.fuente_hp.render(
            f'HP {self.vida}/{self.vida_maxima}', True, 'white'
        )
        self.pantalla.blit(etiqueta_hp, etiqueta_hp.get_rect(center=self.rectangulo_hp.center))
        if self.estado_accion in ('menu', 'alma'):
            for indice, (image, rect) in enumerate(
                zip(self.botones, self.rectangulos_botones)
            ):
                if indice == self.seleccion:
                    pygame.draw.rect(
                        self.pantalla, 'white', rect.inflate(12, 12), width=3
                    )
                self.pantalla.blit(image, rect)

    def dibujar_objetivo(self):
        instruccion = self.fuente_objetivo.render(
            'Selecciona un enemigo', True, 'white'
        )
        self.pantalla.blit(
            instruccion,
            instruccion.get_rect(
                center=(self.area_alma.centerx, self.area_alma.top + 38)
            ),
        )
        etiqueta = self.fuente_objetivo.render('Mago', True, 'white')
        self.pantalla.blit(
            etiqueta,
            etiqueta.get_rect(
                center=(self.area_alma.centerx, self.rectangulo_barra_mago.top - 18)
            ),
        )
        self.dibujar_barra_mago()
        selector = self.alma.get_rect(
            midright=(self.rectangulo_barra_mago.left - 10, self.rectangulo_barra_mago.centery)
        )
        self.pantalla.blit(self.alma, selector)

    def dibujar_barra_mago(self):
        pygame.draw.rect(self.pantalla, (75, 20, 20), self.rectangulo_barra_mago)
        ancho_vida = round(
            self.rectangulo_barra_mago.width
            * self.vida_mago
            / self.vida_mago_maxima
        )
        pygame.draw.rect(
            self.pantalla,
            (60, 200, 80),
            (
                self.rectangulo_barra_mago.x,
                self.rectangulo_barra_mago.y,
                ancho_vida,
                self.rectangulo_barra_mago.height,
            ),
        )
        pygame.draw.rect(
            self.pantalla, 'white', self.rectangulo_barra_mago, width=2
        )

    def dibujar_info_villano(self):
        area = self.area_alma
        titulo = self.fuente_item.render('Información del villano', True, 'white')
        self.pantalla.blit(
            titulo,
            titulo.get_rect(center=(area.centerx, area.top + 30)),
        )
        for indice, linea in enumerate(
            ('El mago que separó su alma', 'de tu cuerpo')
        ):
            descripcion = self.fuente_info.render(linea, True, 'white')
            self.pantalla.blit(
                descripcion,
                descripcion.get_rect(
                    center=(area.centerx, area.top + 68 + indice * 25)
                ),
            )

        vida = self.fuente_info.render(
            f'Vida del Mago: {self.vida_mago}/{self.vida_mago_maxima}',
            True,
            'white',
        )
        self.pantalla.blit(
            vida,
            vida.get_rect(
                center=(area.centerx, self.rectangulo_barra_mago.top - 18)
            ),
        )
        self.dibujar_barra_mago()

        dano_normal = self.fuente_item_pequena.render(
            f'Daño de las balas: {DANO_BALA} HP', True, 'white'
        )
        dano_guardia = self.fuente_item_pequena.render(
            f'Con GUARD: {round(DANO_BALA * MULTIPLICADOR_GUARDIA)} HP',
            True,
            'white',
        )
        self.pantalla.blit(
            dano_normal,
            dano_normal.get_rect(
                center=(area.centerx, area.bottom - 58)
            ),
        )
        self.pantalla.blit(
            dano_guardia,
            dano_guardia.get_rect(
                center=(area.centerx, area.bottom - 34)
            ),
        )
        volver = self.fuente_item_pequena.render(
            'Enter para continuar', True, (190, 190, 190)
        )
        self.pantalla.blit(
            volver,
            volver.get_rect(center=(area.centerx, area.bottom - 10)),
        )

    def dibujar_inventario(self):
        titulo = self.fuente_item.render(
            'Pociones de curación', True, 'white'
        )
        self.pantalla.blit(
            titulo,
            titulo.get_rect(
                center=(self.area_alma.centerx, self.area_alma.top + 38)
            ),
        )
        if self.pociones_disponibles == 0:
            texto = self.fuente_item.render(
                'No quedan pociones', True, 'white'
            )
            self.pantalla.blit(texto, texto.get_rect(center=self.area_alma.center))
            return

        ancho_boton = 100
        alto_boton = 48
        espacio = 16
        ancho_total = (
            self.pociones_disponibles * ancho_boton
            + (self.pociones_disponibles - 1) * espacio
        )
        x_inicio = self.area_alma.centerx - ancho_total // 2
        y_boton = self.area_alma.centery - alto_boton // 2
        for indice in range(self.pociones_disponibles):
            boton = pygame.Rect(
                x_inicio + indice * (ancho_boton + espacio),
                y_boton,
                ancho_boton,
                alto_boton,
            )
            seleccionado = indice == self.seleccion_pocion
            pygame.draw.rect(
                self.pantalla,
                (45, 35, 25) if seleccionado else 'black',
                boton,
            )
            pygame.draw.rect(
                self.pantalla,
                (255, 220, 80) if seleccionado else 'white',
                boton,
                width=3 if seleccionado else 1,
            )
            texto_boton = self.fuente_item.render(
                'Poción',
                True,
                (255, 220, 80) if seleccionado else 'white',
            )
            self.pantalla.blit(
                texto_boton,
                texto_boton.get_rect(center=boton.center),
            )

        if self.mensaje_item:
            pie = self.fuente_item_pequena.render(
                self.mensaje_item, True, 'white'
            )
        else:
            pie = self.fuente_item_pequena.render(
                f'Cura {CURACION_POCION} HP | Disponibles: {self.pociones_disponibles}',
                True,
                'white',
            )
        self.pantalla.blit(
            pie,
            pie.get_rect(
                center=(self.area_alma.centerx, self.area_alma.bottom - 25)
            ),
        )
