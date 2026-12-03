import pygame

pygame.init()

canvas = pygame.Surface((480, 270))

ventana = pygame.display.set_mode((960, 800))
pygame.display.set_caption("MIRROR SOUL")

#Campo
img_campo = pygame.image.load("campo.png").convert_alpha()
campo_x = 100
campo_y = 90

# Jugador
img_jugador = pygame.image.load("corazon.png").convert_alpha()
mascara_jugador = pygame.mask.from_surface(img_jugador)
jugador_x = 234.5
jugador_y = 130.5

jugador_x_cambio=0
jugador_y_cambio=0

def jugador(x, y):
    canvas.blit(img_jugador, (x, y))
def campo(x, y):
    canvas.blit(img_campo, (x, y))

ejecutando = True

while ejecutando:

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type==pygame.KEYDOWN:
            if evento.key==pygame.K_LEFT:
                jugador_x_cambio=-0.2
            if evento.key==pygame.K_RIGHT:
                jugador_x_cambio=0.2
            if evento.key==pygame.K_UP:
                jugador_y_cambio=-0.2
            if evento.key==pygame.K_DOWN:
                jugador_y_cambio=0.2

        if evento.type==pygame.KEYUP:
            if evento.key==pygame.K_LEFT or evento.key==pygame.K_RIGHT:
                jugador_x_cambio=0
            if evento.key==pygame.K_UP or evento.key==pygame.K_DOWN:
                jugador_y_cambio=0

    jugador_y+=jugador_y_cambio
    jugador_x+=jugador_x_cambio
    if jugador_x<=105:
        jugador_x=105
    elif jugador_x>=364:
        jugador_x=364


    if jugador_y<=95:
        jugador_y=95
    elif jugador_y>=229:
        jugador_y=229

    # Dibujar en resolución interna
    canvas.fill((0, 0, 0))
    campo(campo_x,campo_y)
    jugador(jugador_x, jugador_y)
    

    # Ampliar imagen sin suavizado
    ventana.blit(
    pygame.transform.scale(canvas, (960, 540)),
    (0, 130)
    )

    pygame.display.flip()

pygame.quit()
