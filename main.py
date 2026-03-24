import pygame
import constantes
from personaje import Personaje
from weapon import Weapon
from texto import DamageText
import os

pygame.init()

# ---------------- FUENTE ---------------- #a
font = pygame.font.Font("assets//font//dungeon-mode.ttf", 25)

# ---------------- VENTANA ---------------- #
ventana = pygame.display.set_mode(
    (constantes.ANCHO_VENTANA, constantes.ALTO_VENTANA)
)
pygame.display.set_caption("sudo")

# ---------------- FUNCIONES ---------------- #

def escalar_img(image, scale):
    w = image.get_width()
    h = image.get_height()
    return pygame.transform.scale(image, (int(w * scale), int(h * scale)))

def nombre_carpetas(directorio):
    return [
        f for f in os.listdir(directorio)
        if os.path.isdir(os.path.join(directorio, f))
    ]

# ---------------- VIDA (IMÁGENES) ---------------- #

vida_cero = pygame.image.load("assets//images//items//life_0.png").convert_alpha()
vida_cero = escalar_img(vida_cero, constantes.SCALA_VIDA)

vida_uno = pygame.image.load("assets//images//items//life_1.png").convert_alpha()
vida_uno = escalar_img(vida_uno, constantes.SCALA_VIDA)

vida_dos = pygame.image.load("assets//images//items//life_2.png").convert_alpha()
vida_dos = escalar_img(vida_dos, constantes.SCALA_VIDA)

vida_tres = pygame.image.load("assets//images//items//life_3.png").convert_alpha()
vida_tres = escalar_img(vida_tres, constantes.SCALA_VIDA)

# ---------------- FUNCION VIDA ---------------- #

def vida_jugador():
    porcentaje = jugador.energia / jugador.energia_max

    if porcentaje > 0.75:
        imagen = vida_tres
    elif porcentaje > 0.5:
        imagen = vida_dos
    elif porcentaje > 0.25:
        imagen = vida_uno
    else:
        imagen = vida_cero

    ventana.blit(imagen, (10, 10))

# ---------------- IMPORTAR PLAYER ---------------- #

animaciones = []
for i in range(7):
    ruta = os.path.join("assets", "images", "characters", "player", f"Player_{i}.png")
    img = pygame.image.load(ruta).convert_alpha()
    img = escalar_img(img, constantes.SCALA_PERSONAJE)
    animaciones.append(img)

# ---------------- ENEMIGOS ---------------- #

directorio_enemigos = os.path.join("assets", "images", "characters", "enemies")
tipo_enemigos = sorted(nombre_carpetas(directorio_enemigos))

animaciones_enemigos = []

for eni in tipo_enemigos:
    lista_temp = []
    ruta_temp = os.path.join(directorio_enemigos, eni)

    archivos = sorted([f for f in os.listdir(ruta_temp) if f.endswith(".png")])

    for archivo in archivos:
        ruta_img = os.path.join(ruta_temp, archivo)
        img_enemigo = pygame.image.load(ruta_img).convert_alpha()
        img_enemigo = escalar_img(img_enemigo, constantes.SCALA_ENEMIGOS)
        lista_temp.append(img_enemigo)

    animaciones_enemigos.append(lista_temp)

# ---------------- ARMAS ---------------- #

ruta_pistola = os.path.join("assets", "images", "weapons", "gun.png")
imagen_pistola = pygame.image.load(ruta_pistola).convert_alpha()
imagen_pistola = escalar_img(imagen_pistola, constantes.SCALA_ARMA)

ruta_laser = os.path.join("assets", "images", "weapons", "laser.png")
imagen_laser = pygame.image.load(ruta_laser).convert_alpha()
imagen_laser = escalar_img(imagen_laser, constantes.SCALA_ARMA)

# ---------------- OBJETOS ---------------- #

jugador = Personaje(400, 100, animaciones, 100)

bash = Personaje(320, 240, animaciones_enemigos[1], 500)

bash_2 = Personaje(480, 240, animaciones_enemigos[1], 500)

smile_0 = Personaje(400, 378, animaciones_enemigos[3], 500)

airmon = Personaje(400, 400, animaciones_enemigos[0], 300)

grupo_enemigos = pygame.sprite.Group()
grupo_enemigos.add(bash, bash_2, smile_0, airmon)

pistola = Weapon(imagen_pistola, imagen_laser)

grupo_bala = pygame.sprite.Group()
grupo_damage_text = pygame.sprite.Group()

# ---------------- MOVIMIENTO ---------------- #

mover_arriba = False
mover_abajo = False
mover_izquierda = False
mover_derecha = False

reloj = pygame.time.Clock()

# ---------------- LOOP PRINCIPAL ---------------- #

run = True
while run:

    reloj.tick(constantes.FPS)
    ventana.fill(constantes.COLOR_BG)

    delta_x = 0
    delta_y = 0

    if mover_derecha:
        delta_x = constantes.VELOCIDAD
    if mover_izquierda:
        delta_x = -constantes.VELOCIDAD
    if mover_arriba:
        delta_y = -constantes.VELOCIDAD
    if mover_abajo:
        delta_y = constantes.VELOCIDAD

    # ---------------- UPDATE ---------------- #

    jugador.movimiento(delta_x, delta_y)
    jugador.update()

    for ene in grupo_enemigos:

        if ene == airmon:
            ene.update(jugador)  # 👈 SOLO ESTE ENEMIGO PERSIGUE
        else:
            ene.update()

    # ---------------- DAÑO POR CONTACTO ---------------- #

    for enemigo in grupo_enemigos:

        if not enemigo.vivo or not jugador.vivo:
            continue

        if jugador.forma.colliderect(enemigo.forma):

            daño, _ = jugador.recibir_dano(10)

            if daño > 0:
                damage_text = DamageText(
                    jugador.forma.centerx,
                    jugador.forma.y,
                    str(daño),
                    (255, 50, 50),
                    font
                )
                grupo_damage_text.add(damage_text)

    # ---------------- DISPARO ---------------- #

    bala = pistola.update(jugador)
    if bala:
        grupo_bala.add(bala)

    grupo_bala.update(grupo_enemigos)

    # ---------------- IMPACTOS ENEMIGOS ---------------- #

    for bala in grupo_bala:
        if bala.hit_enemy:

            enemigo, daño = bala.hit_enemy

            color = (0, 255, 29)
            if bala.critico:
                color = (255, 255, 0)

            damage_text = DamageText(
                enemigo.forma.centerx,
                enemigo.forma.y,
                str(daño),
                color,
                font
            )

            grupo_damage_text.add(damage_text)
            bala.hit_enemy = None

    grupo_damage_text.update()

    # ---------------- DIBUJO ---------------- #

    jugador.dibujar(ventana)

    for ene in grupo_enemigos:
        ene.dibujar(ventana)

    pistola.dibujar(ventana)

    for bala in grupo_bala:
        bala.dibujar(ventana)

    grupo_damage_text.draw(ventana)

    # VIDA EN PANTALLA
    vida_jugador()

    # ---------------- EVENTOS ---------------- #

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                mover_izquierda = True
            if event.key == pygame.K_d:
                mover_derecha = True
            if event.key == pygame.K_w:
                mover_arriba = True
            if event.key == pygame.K_s:
                mover_abajo = True

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                mover_izquierda = False
            if event.key == pygame.K_d:
                mover_derecha = False
            if event.key == pygame.K_w:
                mover_arriba = False
            if event.key == pygame.K_s:
                mover_abajo = False

    pygame.display.update()

pygame.quit()