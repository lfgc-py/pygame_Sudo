import pygame
import random


class DamageText(pygame.sprite.Sprite):
    def __init__(self, x, y, damage, color, font):
        super().__init__()

        # ---------------- TEXTO ---------------- #
        self.font = font
        self.color = color
        self.text = str(damage)

        self.image = self.font.render(self.text, True, self.color)
        self.rect = self.image.get_rect(center=(x, y))

        # ---------------- POSICIÓN (FLOAT PARA SUAVIDAD) ---------------- #
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        # ---------------- MOVIMIENTO ---------------- #
        self.vel_y = -1.2
        self.vel_x = random.uniform(-0.5, 0.5)

        # ---------------- TIEMPO DE VIDA ---------------- #
        self.tiempo_vida = 30

        # ---------------- TRANSPARENCIA ---------------- #
        self.alpha = 255
        self.fade_speed = 2

    def update(self):

        # ---------------- MOVIMIENTO ---------------- #
        self.pos_x += self.vel_x
        self.pos_y += self.vel_y

        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)

        # ---------------- VIDA ---------------- #
        self.tiempo_vida -= 1

        # ---------------- FADE OUT ---------------- #
        self.alpha -= self.fade_speed
        if self.alpha < 0:
            self.alpha = 0

        self.image.set_alpha(self.alpha)

        # ---------------- ELIMINACIÓN ---------------- #
        if self.tiempo_vida <= 0 or self.alpha == 0:
            self.kill()