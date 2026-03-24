import pygame
import constantes
import math
import random


# ---------------- CLASE ARMA ---------------- #

class Weapon():

    def __init__(self, image, imagen_bala):

        self.imagen_original = image
        self.imagen = image
        self.angulo = 0
        self.forma = self.imagen.get_rect()

        self.imagen_bala = imagen_bala

        # distancia desde el centro del arma hasta la boca del cañón
        self.muzzle_offset = pygame.math.Vector2(-20, 0)

        self.disparada = False
        self.ultimo_disparo = 0

    def update(self, player):

        disparo_cooldown = constantes.COOLDOWN_BALAS
        bala = None

        # ---------------- POSICIÓN DEL ARMA ---------------- #

        self.forma.center = player.forma.center
        self.forma.y -= 25

        if player.flip:
            self.forma.x += player.forma.width / 2
        else:
            self.forma.x -= player.forma.width / 2

        # ---------------- ROTACIÓN HACIA MOUSE ---------------- #

        mouse_x, mouse_y = pygame.mouse.get_pos()

        dx = mouse_x - self.forma.centerx
        dy = mouse_y - self.forma.centery

        self.angulo = math.degrees(math.atan2(-dy, dx))

        self.imagen = pygame.transform.rotate(self.imagen_original, self.angulo)
        self.forma = self.imagen.get_rect(center=self.forma.center)

        # ---------------- DISPARO ---------------- #

        if pygame.mouse.get_pressed()[0] and not self.disparada:

            if pygame.time.get_ticks() - self.ultimo_disparo >= disparo_cooldown:

                # calcular salida del disparo desde el cañón
                offset_rotado = self.muzzle_offset.rotate(-self.angulo)

                spawn_x = self.forma.centerx + offset_rotado.x
                spawn_y = self.forma.centery + offset_rotado.y

                bala = Bullet(self.imagen_bala, spawn_x, spawn_y, self.angulo)

                self.disparada = True
                self.ultimo_disparo = pygame.time.get_ticks()

        # reset del click
        if not pygame.mouse.get_pressed()[0]:
            self.disparada = False

        return bala

    def dibujar(self, interfaz):
        interfaz.blit(self.imagen, self.forma)


# ---------------- CLASE BALA ---------------- #

class Bullet(pygame.sprite.Sprite):

    def __init__(self, image, x, y, angle):

        super().__init__()

        self.imagen_original = image
        self.angulo = angle

        self.image = pygame.transform.rotate(self.imagen_original, self.angulo)
        self.rect = self.image.get_rect(center=(x, y))

        # ---------------- DAÑO ---------------- #
        self.damage = 15 + random.randint(-7, 7)

        # críticos
        self.critico = random.random() < 0.2
        if self.critico:
            self.damage *= 2

        # enemigo impactado y daño real
        self.hit_enemy = None

        # ---------------- MOVIMIENTO ---------------- #
        velocidad = constantes.VELOCIDAD_BALA
        self.vel_x = math.cos(math.radians(self.angulo)) * velocidad
        self.vel_y = -math.sin(math.radians(self.angulo)) * velocidad

        # flag para saber si ya colisionó
        self.colisiono = False

    def update(self, lista_enemigos):

        # ---------------- MOVIMIENTO ---------------- #
        if not self.colisiono:
            self.rect.x += self.vel_x
            self.rect.y += self.vel_y

        # ---------------- FUERA DE PANTALLA ---------------- #
        if (
            self.rect.right < 0 or
            self.rect.left > constantes.ANCHO_VENTANA or
            self.rect.bottom < 0 or
            self.rect.top > constantes.ALTO_VENTANA
        ):
            self.kill()
            return

        # ---------------- COLISIÓN ---------------- #
        if not self.colisiono:
            for enemigo in lista_enemigos:

                if not enemigo.vivo:
                    continue

                if enemigo.forma.colliderect(self.rect):

                    daño = self.damage

                    if hasattr(enemigo, "recibir_dano"):
                        daño_real, muerto = enemigo.recibir_dano(daño)
                    else:
                        enemigo.energia -= daño
                        daño_real = daño
                        muerto = False

                    # guardar impacto para main.py (para DamageText)
                    self.hit_enemy = (enemigo, daño_real)

                    # marcar colisión pero no eliminar aún
                    self.colisiono = True

                    # detener la bala
                    self.vel_x = 0
                    self.vel_y = 0

                    # matar enemigo si murió
                    if muerto:
                        enemigo.kill()

                    # SALIR DEL BUCLE
                    break

        # Si ya procesó el hit y el texto flotante fue generado en main.py, eliminar bala
        if self.colisiono and self.hit_enemy is None:
            self.kill()

    def dibujar(self, interfaz):
        interfaz.blit(self.image, self.rect)