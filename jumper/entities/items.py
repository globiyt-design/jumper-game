# монеты и бонусы

import math
import random
import pygame
from ..resources import (
    coin_frames,
    gem_frames,
    heart_img,
    jetpack_img,
    magnet_img,
    shield_img,
    star_img,
)


# монета или кристалл
class Pickup:
    def __init__(self, x, y, kind="coin"):
        self.kind = kind
        size = 26 if kind == "coin" else 28
        self.rect = pygame.Rect(int(x), int(y), size, size)
        self.fx, self.fy = float(x), float(y)
        self.anim = random.uniform(0, 4)

    def update(self, dt):
        self.anim = (self.anim + dt * 9) % 4

    def scroll(self, s):
        self.fy += s
        self.rect.y = int(self.fy)

    def pull_to(self, tx, ty, dt, speed=560.0):
        dx, dy = tx - self.rect.centerx, ty - self.rect.centery
        d = math.hypot(dx, dy) or 1.0
        self.fx += dx / d * speed * dt
        self.fy += dy / d * speed * dt
        self.rect.topleft = (int(self.fx), int(self.fy))

    def draw(self, surf):
        frames = coin_frames if self.kind == "coin" else gem_frames
        surf.blit(frames[int(self.anim) % 4], self.rect.topleft)


class Powerup:
    SIZES = {"shield": (30, 30), "jetpack": (34, 42), "magnet": None, "star": (30, 30), "heart": (30, 26)}

    def __init__(self, x, y, kind):
        self.kind = kind
        if kind == "magnet":
            w, h = magnet_img.get_size()
        else:
            w, h = self.SIZES[kind]
        self.rect = pygame.Rect(int(x), int(y), w, h)
        self.bob = random.uniform(0, 6.28)

    def update(self, dt):
        self.bob += dt * 4

    def scroll(self, s):
        self.rect.y += s

    def draw(self, surf):
        dy = int(math.sin(self.bob) * 4)
        img = {"shield": shield_img, "jetpack": jetpack_img, "magnet": magnet_img, "star": star_img, "heart": heart_img}[self.kind]
        surf.blit(img, (self.rect.x, self.rect.y + dy))
