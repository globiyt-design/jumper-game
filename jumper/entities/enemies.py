# враги и ловушки

import math
import random
import pygame
from ..resources import (
    asteroid_frames,
    bat_frames,
    bee_frames,
    font_small,
    ghost_frames,
    icicle_img,
    meteor_img,
    mine_img,
    rock_img,
    saw_frames,
    slime_frames,
    spider_frames,
    spike_img,
    ufo_frames,
)
from ..settings import BLACK, HEIGHT, RED, WIDTH, YELLOW


# общий класс для врагов и ловушек
class Hazard:
    kind = "hazard"
    stompable = False  # можно сбить прыжком
    pops_on_shield = True  # пропадает если щит принял удар
    screen_space = False  # не двигается вместе с камерой

    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(int(x), int(y), w, h)
        self.fy = float(y)
        self.fx = float(x)

    def scroll(self, s):
        self.fy += s
        self.rect.y = int(self.fy)

    def hit_rects(self):
        return [self.rect.inflate(-10, -8)]

    def update(self, dt, game):
        pass

    def draw(self, surf, t):
        pass

    def offscreen(self):
        return self.rect.top > HEIGHT + 80


class Bat(Hazard):
    kind = "bat"
    stompable = True

    def __init__(self, x, y):
        super().__init__(x, y, 46, 30)
        self.vx = random.choice([-140.0, 140.0])
        self.anim = random.uniform(0, 2)
        self.ph = random.uniform(0, 6.28)

    def update(self, dt, game):
        self.anim = (self.anim + dt * 8) % 2
        self.ph += dt * 3
        self.fx += self.vx * dt
        if self.fx <= 8:
            self.fx, self.vx = 8.0, abs(self.vx)
        elif self.fx + self.rect.width >= WIDTH - 8:
            self.fx, self.vx = WIDTH - 8.0 - self.rect.width, -abs(self.vx)
        self.rect.x = int(self.fx)
        self.rect.y = int(self.fy + math.sin(self.ph) * 9)

    def draw(self, surf, t):
        frame = bat_frames[int(self.anim) % 2]
        if self.vx < 0:
            frame = pygame.transform.flip(frame, True, False)
        surf.blit(frame, self.rect.topleft)


class Bee(Hazard):
    kind = "bee"
    stompable = True

    def __init__(self, x, y):
        super().__init__(x, y, 40, 30)
        self.vx = random.choice([-95.0, 95.0])
        self.anim = random.uniform(0, 2)
        self.ph = random.uniform(0, 6.28)

    def update(self, dt, game):
        self.anim = (self.anim + dt * 14) % 2
        self.ph += dt * 2.6
        self.fx += self.vx * dt
        if self.fx <= 6:
            self.fx, self.vx = 6.0, abs(self.vx)
        elif self.fx + self.rect.width >= WIDTH - 6:
            self.fx, self.vx = WIDTH - 6.0 - self.rect.width, -abs(self.vx)
        self.rect.x = int(self.fx)
        self.rect.y = int(self.fy + math.sin(self.ph) * 38)

    def draw(self, surf, t):
        frame = bee_frames[int(self.anim) % 2]
        if self.vx < 0:
            frame = pygame.transform.flip(frame, True, False)
        surf.blit(frame, frame.get_rect(center=self.rect.center))


class Spike(Hazard):
    kind = "spike"

    def __init__(self, x, y):
        super().__init__(x, y, 44, 22)

    def hit_rects(self):
        return [self.rect.inflate(-12, -8)]

    def draw(self, surf, t):
        surf.blit(spike_img, self.rect.topleft)


# пила ездит по рельсе
class Saw(Hazard):
    kind = "saw"
    pops_on_shield = False

    def __init__(self, y, speed):
        super().__init__(random.randint(20, WIDTH - 60), y, 34, 34)
        self.vx = random.choice([-1, 1]) * speed
        self.angle = 0.0

    def update(self, dt, game):
        self.angle += dt * 12
        self.fx += self.vx * dt
        if self.fx <= 6:
            self.fx, self.vx = 6.0, abs(self.vx)
        elif self.fx + 34 >= WIDTH - 6:
            self.fx, self.vx = WIDTH - 40.0, -abs(self.vx)
        self.rect.x = int(self.fx)

    def hit_rects(self):
        return [self.rect.inflate(-8, -8)]

    def draw(self, surf, t):
        cy = self.rect.centery
        pygame.draw.line(surf, (70, 78, 104), (0, cy), (WIDTH, cy), 3)
        for x in range(8, WIDTH, 40):
            pygame.draw.circle(surf, (110, 120, 150), (x, cy), 3)
        frame = saw_frames[int(self.angle * 2) % 12]
        surf.blit(frame, frame.get_rect(center=self.rect.center))


# призрак: опасен только когда его хорошо видно
class Ghost(Hazard):
    kind = "ghost"

    def __init__(self, x, y):
        super().__init__(x, y, 40, 46)
        self.ph = random.uniform(0, 6.28)
        self.anim = 0.0
        self.alpha_cache = {}

    def solid(self):
        return (math.sin(self.ph) * 0.5 + 0.5) > 0.5

    def update(self, dt, game):
        self.ph += dt * 2.4
        self.anim = (self.anim + dt * 3) % 2
        if abs(game.player.rect.centery - self.rect.centery) < 360:
            d = game.player.rect.centerx - self.rect.centerx
            self.fx += max(-1, min(1, d / 40.0)) * 40 * dt
        self.fx = max(4.0, min(WIDTH - 44.0, self.fx))
        self.rect.x = int(self.fx)
        self.rect.y = int(self.fy + math.sin(self.ph * 1.5) * 12)

    def hit_rects(self):
        return [self.rect.inflate(-14, -12)] if self.solid() else []

    def draw(self, surf, t):
        a = (math.sin(self.ph) * 0.5 + 0.5)
        level = int(60 + a * 195) // 20 * 20
        key = (int(self.anim) % 2, level)
        if key not in self.alpha_cache:
            spr = ghost_frames[key[0]].copy()
            spr.set_alpha(level)
            self.alpha_cache[key] = spr
        surf.blit(self.alpha_cache[key], self.rect.topleft)
        if self.solid():
            pygame.draw.circle(surf, (190, 120, 255), (self.rect.centerx, self.rect.top - 6), 3)


# нло мигает и бьет лучом вниз
class Ufo(Hazard):
    kind = "ufo"
    pops_on_shield = False
    IDLE, CHARGE, FIRE = 0, 1, 2

    def __init__(self, x, y):
        super().__init__(x, y, 66, 30)
        self.vx = random.choice([-70.0, 70.0])
        self.state = self.IDLE
        self.timer = random.uniform(1.4, 2.6)
        self.anim = 0.0

    def update(self, dt, game):
        self.anim = (self.anim + dt * 4) % 2
        self.timer -= dt
        on_screen = 20 < self.rect.top < HEIGHT - 260
        if self.state == self.IDLE:
            self.fx += self.vx * dt
            if self.fx <= 6:
                self.fx, self.vx = 6.0, abs(self.vx)
            elif self.fx + 66 >= WIDTH - 6:
                self.fx, self.vx = WIDTH - 72.0, -abs(self.vx)
            self.rect.x = int(self.fx)
            if self.timer <= 0 and on_screen:
                self.state, self.timer = self.CHARGE, 1.2
                game.audio.play("warn")
            elif self.timer <= 0:
                self.timer = 0.3
        elif self.state == self.CHARGE and self.timer <= 0:
            self.state, self.timer = self.FIRE, 0.45
            game.audio.play("laser")
            game.shake_time, game.shake_mag = 0.2, 3
        elif self.state == self.FIRE and self.timer <= 0:
            self.state, self.timer = self.IDLE, random.uniform(2.0, 3.2)

    def beam_rect(self):
        top = self.rect.bottom - 4
        return pygame.Rect(self.rect.centerx - 11, top, 22, max(0, HEIGHT - top))

    def hit_rects(self):
        rects = [self.rect.inflate(-16, -14)]
        if self.state == self.FIRE:
            rects.append(self.beam_rect())
        return rects

    def draw(self, surf, t):
        b = self.beam_rect()
        if self.state == self.CHARGE:
            if int(self.timer * 14) % 2 == 0:
                g = pygame.Surface((6, b.height), pygame.SRCALPHA)
                g.fill((255, 80, 90, 110))
                surf.blit(g, (self.rect.centerx - 3, b.top))
            pygame.draw.circle(surf, (255, 90, 90), (self.rect.centerx, self.rect.bottom), 6)
        elif self.state == self.FIRE:
            g = pygame.Surface((b.width, b.height), pygame.SRCALPHA)
            g.fill((255, 70, 90, 120))
            pygame.draw.rect(g, (255, 210, 220, 230), (b.width // 2 - 4, 0, 8, b.height))
            surf.blit(g, b.topleft)
        surf.blit(ufo_frames[int(self.anim) % 2], self.rect.topleft)


# метеорит падает после значка !
class Meteor(Hazard):
    kind = "meteor"
    screen_space = True

    def __init__(self, speed):
        x = random.randint(30, WIDTH - 30)
        super().__init__(x - 14, -60, 28, 40)
        self.warn = 1.2
        self.x = float(x)
        self.y = -40.0
        self.vx = random.uniform(-150, 150)
        self.vy = speed
        self.launched = False
        self.warn_y = 14

    def update(self, dt, game):
        if self.warn > 0:
            self.warn -= dt
            if self.warn <= 0:
                self.launched = True
                game.audio.play("meteor")
            return
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rect.center = (int(self.x), int(self.y))

    def hit_rects(self):
        return [self.rect.inflate(-6, -8)] if self.launched else []

    def offscreen(self):
        return self.launched and (self.y > HEIGHT + 80 or self.y < -120 or self.x < -80 or self.x > WIDTH + 80)

    def scroll(self, s):
        pass

    def draw(self, surf, t):
        if not self.launched:
            if int(self.warn * 10) % 2 == 0:
                wy = self.warn_y
                pygame.draw.polygon(surf, RED, [(self.x, wy), (self.x - 14, wy + 26), (self.x + 14, wy + 26)])
                pygame.draw.polygon(surf, YELLOW, [(self.x, wy + 6), (self.x - 9, wy + 23), (self.x + 9, wy + 23)])
                ex = font_small.render("!", True, BLACK)
                surf.blit(ex, (self.x - ex.get_width() // 2, wy + 7))
            return
        ang = math.degrees(math.atan2(self.vx, self.vy))
        spr = pygame.transform.rotate(meteor_img, ang)
        surf.blit(spr, spr.get_rect(center=(int(self.x), int(self.y))))


# камни в горах
class Rockfall(Meteor):
    kind = "rock"

    def __init__(self, speed):
        super().__init__(speed)
        self.vx = 0.0
        self.rect.width, self.rect.height = 30, 30

    def draw(self, surf, t):
        if not self.launched:
            Meteor.draw(self, surf, t)
            return
        spr = pygame.transform.rotate(rock_img, (t * 220) % 360)
        surf.blit(spr, spr.get_rect(center=(int(self.x), int(self.y))))


# огненный шар летит снизу
class Fireball(Meteor):
    kind = "fireball"

    def __init__(self, speed):
        super().__init__(speed)
        self.y = HEIGHT + 40.0
        self.vx = random.uniform(-70, 70)
        self.vy = -speed
        self.warn_y = HEIGHT - 52


# слизень ходит по платформе
class Slime(Hazard):
    kind = "slime"
    stompable = True

    def __init__(self, plat_rect):
        super().__init__(plat_rect.x + 12, plat_rect.y - 26, 40, 26)
        self.min_x = plat_rect.left + 4
        self.max_x = plat_rect.right - 44
        self.vx = random.choice([-48.0, 48.0])
        self.anim = random.uniform(0, 2)

    def update(self, dt, game):
        self.anim = (self.anim + dt * 4) % 2
        self.fx += self.vx * dt
        if self.fx <= self.min_x:
            self.fx, self.vx = float(self.min_x), abs(self.vx)
        elif self.fx >= self.max_x:
            self.fx, self.vx = float(self.max_x), -abs(self.vx)
        self.rect.x = int(self.fx)

    def draw(self, surf, t):
        frame = slime_frames[int(self.anim) % 2]
        if self.vx < 0:
            frame = pygame.transform.flip(frame, True, False)
        surf.blit(frame, (self.rect.x - 2, self.rect.y - 2))


# паук на нити
class Spider(Hazard):
    kind = "spider"
    stompable = True

    def __init__(self, x, anchor_y):
        super().__init__(x, anchor_y, 38, 34)
        self.ph = random.uniform(0, 6.28)
        self.speed = random.uniform(1.4, 2.0)
        self.anim = 0.0

    def update(self, dt, game):
        self.ph += dt * self.speed
        self.anim = (self.anim + dt * 5) % 2
        self.rect.x = int(self.fx)
        self.rect.y = int(self.fy + 22 + (math.sin(self.ph) + 1) * 56)

    def hit_rects(self):
        return [self.rect.inflate(-8, -6)]

    def draw(self, surf, t):
        cx = self.rect.centerx
        pygame.draw.line(surf, (215, 220, 232), (cx, int(self.fy)), (cx, self.rect.y + 6), 1)
        pygame.draw.circle(surf, (120, 96, 70), (cx, int(self.fy)), 3)
        surf.blit(spider_frames[int(self.anim) % 2], (self.rect.x - 3, self.rect.y - 1))


# сосулька висит под платформой и падает когда игрок снизу
class Icicle(Hazard):
    kind = "icicle"

    def __init__(self, x, y):
        super().__init__(x, y, 18, 44)
        self.state = "hang"
        self.timer = 0.0
        self.vy = 0.0

    def update(self, dt, game):
        p = game.player
        if self.state == "hang":
            under = abs(p.rect.centerx - self.rect.centerx) < 50 and 0 < p.rect.top - self.rect.bottom < 420
            if under:
                self.state, self.timer = "shake", 0.5
                game.audio.play("warn")
        elif self.state == "shake":
            self.timer -= dt
            if self.timer <= 0:
                self.state = "fall"
                game.particles.burst(self.rect.centerx, self.rect.top, (200, 235, 255), 8, 120, 0.4, 2, 300)
        else:
            self.vy = min(1000.0, self.vy + 2200.0 * dt)
            self.fy += self.vy * dt
            self.rect.y = int(self.fy)

    def hit_rects(self):
        # опасна только когда падает
        return [self.rect.inflate(-6, -4)] if self.state == "fall" else []

    def draw(self, surf, t):
        dx = random.randint(-2, 2) if self.state == "shake" else 0
        surf.blit(icicle_img, (self.rect.x + dx, self.rect.y))


class Mine(Hazard):
    kind = "mine"

    def __init__(self, x, y):
        super().__init__(x, y, 42, 42)
        self.ph = random.uniform(0, 6.28)

    def update(self, dt, game):
        self.ph += dt * 3
        self.rect.x = int(self.fx)
        self.rect.y = int(self.fy + math.sin(self.ph) * 6)

    def hit_rects(self):
        return [self.rect.inflate(-12, -12)]

    def draw(self, surf, t):
        surf.blit(mine_img, self.rect.topleft)
        if int(t * 3) % 2 == 0:
            pygame.draw.circle(surf, (255, 90, 90), self.rect.center, 5)


class Asteroid(Hazard):
    kind = "asteroid"

    def __init__(self, x, y):
        super().__init__(x, y, 54, 54)
        self.vx = random.choice([-1, 1]) * random.uniform(40, 75)
        self.angle = random.uniform(0, 360)

    def update(self, dt, game):
        self.angle += dt * 40
        self.fx += self.vx * dt
        if self.fx <= 4:
            self.fx, self.vx = 4.0, abs(self.vx)
        elif self.fx + 54 >= WIDTH - 4:
            self.fx, self.vx = WIDTH - 58.0, -abs(self.vx)
        self.rect.x = int(self.fx)

    def hit_rects(self):
        return [self.rect.inflate(-16, -16)]

    def draw(self, surf, t):
        frame = asteroid_frames[int(self.angle / 30) % 12]
        surf.blit(frame, frame.get_rect(center=self.rect.center))
