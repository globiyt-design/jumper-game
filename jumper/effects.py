# частицы и всплывающий текст

import math
import random
import pygame
from .resources import font_small
from .settings import YELLOW


class Particles:
    def __init__(self):
        self.items = []  # x, y, vx, vy, жизнь, макс жизнь, цвет, размер, гравитация

    def burst(self, x, y, color, n=10, speed=200, life=0.5, size=3, gravity=500, up=False):
        for _ in range(n):
            ang = random.uniform(0, math.tau) if not up else random.uniform(math.pi * 1.1, math.pi * 1.9)
            sp = random.uniform(speed * 0.35, speed)
            lf = random.uniform(life * 0.6, life)
            self.items.append([x, y, math.cos(ang) * sp, math.sin(ang) * sp, lf, lf, color, size, gravity])

    def trail(self, x, y, color, size=3, life=0.3):
        self.items.append([x + random.uniform(-4, 4), y, random.uniform(-30, 30), random.uniform(40, 120), life, life, color, size, 0])

    def scroll(self, s):
        for p in self.items:
            p[1] += s

    def update(self, dt):
        for p in self.items[:]:
            p[4] -= dt
            if p[4] <= 0:
                self.items.remove(p)
                continue
            p[3] += p[8] * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt

    def draw(self, surf):
        for x, y, _vx, _vy, life, maxlife, col, size, _g in self.items:
            s = max(1, int(size * life / maxlife + 0.5))
            pygame.draw.rect(surf, col, (int(x), int(y), s, s))


class FloatTexts:
    def __init__(self):
        self.items = []  # картинка, x, y, жизнь

    def add(self, text, x, y, color=YELLOW):
        surf = font_small.render(text, True, color)
        self.items.append([surf, x - surf.get_width() / 2, y, 1.0])

    def scroll(self, s):
        for it in self.items:
            it[2] += s

    def update(self, dt):
        for it in self.items[:]:
            it[3] -= dt
            it[2] -= 40 * dt
            if it[3] <= 0:
                self.items.remove(it)

    def draw(self, surf):
        for s, x, y, life in self.items:
            s.set_alpha(int(255 * min(1.0, life * 2)))
            surf.blit(s, (int(x), int(y)))
