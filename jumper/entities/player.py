# игрок

import math
import random
import pygame
from ..resources import img_fall, img_idle, img_jump, img_run
from ..settings import (
    COYOTE_TIME,
    CYAN,
    DOUBLE_JUMP_V,
    GRAVITY,
    HEIGHT,
    JETPACK_AFTER_INVULN,
    JUMP_BUFFER,
    JUMP_V,
    MAX_FALL,
    MOVE_SPEED,
    START_HEARTS,
    WIDTH,
)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 23, HEIGHT - 110, 46, 52)
        self.fx, self.fy = float(self.rect.x), float(self.rect.y)
        self.vx = 0.0
        self.vy = JUMP_V
        self.facing_right = True
        self.anim = 0.0
        self.shield = False
        self.jetpack_timer = 0.0
        self.magnet_timer = 0.0
        self.invuln = 0.0
        self.grounded = False
        self.platform = None
        self.coyote = 0.0
        self.jump_buffer = 0.0
        self.air_jumps = 1
        self.on_ice = False
        self.prev_bottom = self.rect.bottom
        self.combo = 0
        self.can_cut = False  # можно ли обрезать прыжок
        self.hearts = START_HEARTS
        self.star_timer = 0.0
        self.max_air = 1  # сколько прыжков в воздухе

    def set_y(self, y):
        self.rect.y = int(y)
        self.fy = float(y)

    # прыжок с земли или в воздухе
    def jump(self):
        if self.jetpack_timer > 0:
            return None
        if self.grounded or self.coyote > 0:
            self.vy = JUMP_V
            self.grounded = False
            self.coyote = 0.0
            self.platform = None
            self.can_cut = True
            return "ground"
        if self.air_jumps > 0:
            self.vy = DOUBLE_JUMP_V
            self.air_jumps -= 1
            self.can_cut = True
            return "air"
        self.jump_buffer = JUMP_BUFFER
        return None

    def cut_jump(self):
        if self.can_cut and self.vy < -300 and self.jetpack_timer <= 0:
            self.vy *= 0.55
        self.can_cut = False

    def update(self, dt, keys):
        move = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move -= 1
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move += 1
            self.facing_right = True

        accel = 3.2 if (self.grounded and self.on_ice) else 16.0
        self.vx += (move * MOVE_SPEED - self.vx) * min(1.0, dt * accel)
        self.fx += self.vx * dt
        if self.fx + self.rect.width < 0:
            self.fx = float(WIDTH)
        elif self.fx > WIDTH:
            self.fx = float(-self.rect.width)
        self.rect.x = int(self.fx)

        self.invuln = max(0.0, self.invuln - dt)
        self.magnet_timer = max(0.0, self.magnet_timer - dt)
        self.star_timer = max(0.0, self.star_timer - dt)
        self.jump_buffer = max(0.0, self.jump_buffer - dt)
        self.prev_bottom = self.rect.bottom

        if self.jetpack_timer > 0:
            self.jetpack_timer -= dt
            self.vy = -1050.0
            self.grounded = False
            if self.jetpack_timer <= 0:
                # конец полета, даем неуязвимость
                self.invuln = max(self.invuln, JETPACK_AFTER_INVULN)
                self.vy = -620.0
        else:
            self.vy = min(MAX_FALL, self.vy + GRAVITY * dt)

        self.fy += self.vy * dt
        self.rect.y = int(round(self.fy))

        if self.grounded:
            self.coyote = COYOTE_TIME
        else:
            self.coyote = max(0.0, self.coyote - dt)

        if abs(self.vx) > 30:
            self.anim = (self.anim + dt * 10) % 4
        else:
            self.anim = 0

    def draw(self, surf):
        if 0 < self.invuln < 0.8 and int(self.invuln * 16) % 2 == 0:
            return  # мигаем в конце неуязвимости
        if self.jetpack_timer > 0:
            img = img_jump
            fh = random.randint(18, 34)
            cx, bt = self.rect.centerx, self.rect.bottom
            pygame.draw.polygon(surf, (255, 140, 30), [(cx - 10, bt), (cx + 10, bt), (cx, bt + fh)])
            pygame.draw.polygon(surf, (255, 240, 110), [(cx - 5, bt), (cx + 5, bt), (cx, bt + fh // 2)])
        elif self.vy < -60:
            img = img_jump
        elif self.vy > 120:
            img = img_fall
        elif abs(self.vx) > 40:
            img = img_run[int(self.anim) % 4]
        else:
            img = img_idle
        if not self.facing_right:
            img = pygame.transform.flip(img, True, False)
        surf.blit(img, self.rect.topleft)
        if self.shield:
            pygame.draw.circle(surf, CYAN, self.rect.center, 34, 3)
        if self.invuln > 0.8 or (self.invuln > 0 and self.jetpack_timer > 0):
            pygame.draw.circle(surf, (190, 235, 255), self.rect.center, 31, 1)
        if self.star_timer > 0:
            hue = int(self.star_timer * 12) % 3
            col = ((255, 215, 60), (255, 120, 200), (120, 230, 255))[hue]
            pygame.draw.circle(surf, col, self.rect.center, 36, 3)
        if self.magnet_timer > 0:
            r = 40 + int(math.sin(self.magnet_timer * 8) * 4)
            pygame.draw.circle(surf, (255, 110, 110), self.rect.center, r, 1)
