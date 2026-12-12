# платформы

import random
import pygame
from ..resources import plat_sprite
from ..settings import PLAT_H, PLAT_W, WIDTH


class Platform:
    def __init__(self, x, y, ptype="normal", is_space=False, width=PLAT_W):
        self.rect = pygame.Rect(int(x), int(y), width, PLAT_H)
        self.fx = float(x)
        self.type = ptype
        self.is_space = is_space
        self.vx = random.choice([-115.0, 115.0]) if ptype == "moving" else 0.0
        self.dx = 0
        self.crumble_t = None  # таймер до разрушения
        self.fall = False
        self.fade_t = None  # таймер для облака
        self.gone = False

    def solid(self):
        return not (self.gone or self.fall)

    def on_land(self):
        if self.type == "crumble" and self.crumble_t is None:
            self.crumble_t = 0.32
        if self.type == "cloud" and self.fade_t is None:
            self.fade_t = 1.0

    def update(self, dt):
        self.dx = 0
        if self.type == "moving":
            old = self.rect.x
            self.fx += self.vx * dt
            if self.fx <= 10:
                self.fx = 10.0
                self.vx = abs(self.vx)
            elif self.fx + self.rect.width >= WIDTH - 10:
                self.fx = WIDTH - 10.0 - self.rect.width
                self.vx = -abs(self.vx)
            self.rect.x = int(self.fx)
            self.dx = self.rect.x - old
        if self.crumble_t is not None and not self.fall:
            self.crumble_t -= dt
            if self.crumble_t <= 0:
                self.fall = True
        if self.fall:
            self.rect.y += int(300 * dt) + 1
        if self.fade_t is not None and not self.gone:
            self.fade_t -= dt
            if self.fade_t <= 0:
                self.gone = True

    def scroll(self, s):
        self.rect.y += s

    def draw(self, surf):
        if self.gone:
            return
        spr = plat_sprite(self.type, self.is_space, self.rect.width)
        pos = self.rect.topleft
        if self.crumble_t is not None and not self.fall:
            pos = (pos[0] + random.randint(-2, 2), pos[1])
        if self.type == "cloud" and self.fade_t is not None:
            spr = spr.copy()
            spr.set_alpha(int(255 * max(0.0, self.fade_t)))
        surf.blit(spr, pos)
