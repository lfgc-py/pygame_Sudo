import pygame
import constantes


class Personaje(pygame.sprite.Sprite):

    def __init__(self, x, y, animaciones, energia):

        super().__init__()

        # ---------------- ESTADO ---------------- #
        self.energia = energia
        self.energia_max = energia
        self.vivo = True

        self.flip = False

        # ---------------- INVULNERABILIDAD ---------------- #
        self.tiempo_ultimo_dano = 0
        self.cooldown_dano = 800  # milisegundos
        self.invulnerable = False

        # ---------------- IA / MOVIMIENTO ---------------- #
        self.velocidad = 2  # velocidad base de enemigos

        # ---------------- ANIMACIÓN ---------------- #
        self.animaciones = animaciones
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()

        self.image = self.animaciones[self.frame_index]

        # ---------------- HITBOX ---------------- #
        self.forma = self.image.get_rect()
        self.forma.center = (x, y)

    # ---------------- UPDATE ---------------- #

    def update(self, objetivo=None):

        if not self.vivo:
            return

        # ---------------- IA: PERSECUCIÓN ---------------- #
        if objetivo is not None:
            dx = objetivo.forma.centerx - self.forma.centerx
            dy = objetivo.forma.centery - self.forma.centery

            distancia = (dx**2 + dy**2) ** 0.5

            # evitar división por cero y que se pegue demasiado
            if distancia > 5:
                dx /= distancia
                dy /= distancia

                self.forma.x += dx * self.velocidad
                self.forma.y += dy * self.velocidad

                # dirección visual
                if dx < 0:
                    self.flip = True
                else:
                    self.flip = False

        # ---------------- INVULNERABILIDAD ---------------- #
        if pygame.time.get_ticks() - self.tiempo_ultimo_dano >= self.cooldown_dano:
            self.invulnerable = False

        # ---------------- ANIMACIÓN ---------------- #
        cooldown_animacion = 100
        centro = self.forma.center

        self.image = self.animaciones[self.frame_index]

        if pygame.time.get_ticks() - self.update_time >= cooldown_animacion:
            self.frame_index += 1
            self.update_time = pygame.time.get_ticks()

        if self.frame_index >= len(self.animaciones):
            self.frame_index = 0

        self.forma = self.image.get_rect(center=centro)

    # ---------------- DIBUJO ---------------- #

    def dibujar(self, interfaz):

        if not self.vivo:
            return

        imagen_flip = pygame.transform.flip(self.image, self.flip, False)

        # parpadeo al recibir daño
        if self.invulnerable:
            if pygame.time.get_ticks() % 200 < 100:
                return

        interfaz.blit(imagen_flip, self.forma)

    # ---------------- MOVIMIENTO ---------------- #

    def movimiento(self, delta_x, delta_y):

        if not self.vivo:
            return

        if delta_x < 0:
            self.flip = True
        elif delta_x > 0:
            self.flip = False

        self.forma.x += delta_x
        self.forma.y += delta_y

    # ---------------- SISTEMA DE DAÑO ---------------- #

    def recibir_dano(self, damage):

        ahora = pygame.time.get_ticks()

        # invulnerabilidad activa
        if ahora - self.tiempo_ultimo_dano < self.cooldown_dano:
            return 0, False

        self.tiempo_ultimo_dano = ahora
        self.invulnerable = True

        if not self.vivo:
            return 0, False

        self.energia -= damage

        print(f"[HIT] Daño: {damage} | Energía restante: {self.energia}")

        muerto = False

        if self.energia <= 0:
            self.energia = 0
            self.vivo = False
            muerto = True

            print("[MUERTE] Personaje eliminado")

        return damage, muerto