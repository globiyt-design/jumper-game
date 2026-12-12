# создание уровня

import random
import pygame
from ..entities.enemies import (
    Asteroid,
    Bat,
    Bee,
    Fireball,
    Ghost,
    Icicle,
    Meteor,
    Mine,
    Rockfall,
    Saw,
    Slime,
    Spider,
    Spike,
    Ufo,
)
from ..entities.items import Pickup, Powerup
from ..entities.platforms import Platform
from ..helpers import zone_index
from ..resources import magnet_img
from ..settings import GOAL_METERS, HEIGHT, PIXELS_PER_METER, PLAT_H, PLAT_W, WIDTH, ZONES


class LevelMixin:
    PLATFORM_TABLES = {
        0: [("normal", 0.74), ("spring", 0.12), ("moving", 0.14)],
        1: [("normal", 0.46), ("mushroom", 0.16), ("moving", 0.14), ("crumble", 0.16), ("spring", 0.08)],
        2: [("normal", 0.42), ("ice", 0.15), ("moving", 0.14), ("spring", 0.08), ("crumble", 0.15), ("boost", 0.06)],
        3: [("normal", 0.25), ("ice", 0.38), ("moving", 0.12), ("crumble", 0.10), ("spring", 0.08), ("boost", 0.07)],
        4: [("normal", 0.28), ("cloud", 0.28), ("moving", 0.16), ("spring", 0.09), ("crumble", 0.10), ("boost", 0.09)],
        5: [("normal", 0.36), ("moving", 0.24), ("boost", 0.12), ("crumble", 0.12), ("spring", 0.08), ("ice", 0.08)],
        6: [("normal", 0.30), ("moving", 0.28), ("boost", 0.14), ("crumble", 0.16), ("spring", 0.12)],
        7: [("normal", 0.30), ("moving", 0.28), ("boost", 0.14), ("crumble", 0.16), ("spring", 0.12)],
    }

    BIG_POOLS = {
        0: {"saw": 1},
        1: {"ghost": 2, "saw": 1},
        2: {"saw": 2, "ghost": 1},
        3: {"ghost": 1, "saw": 1},
        4: {"saw": 1, "ufo": 1},
        5: {"ufo": 2, "mine": 1},
        6: {"mine": 2, "asteroid": 2, "ufo": 1},
        7: {"ufo": 1, "mine": 1, "asteroid": 1},
    }

    def _platform_type(self, m):
        if m < 150:
            table = [("normal", 0.86), ("spring", 0.14)]
        else:
            table = self.PLATFORM_TABLES[zone_index(m)]
        r, acc = random.random(), 0.0
        for name, w in table:
            acc += w
            if r < acc:
                return name
        return table[0][0]

    def spawn_above(self, target_y):
        while self.highest_y > target_y:
            px_from_start = self.climbed + (HEIGHT - self.highest_y)
            m = px_from_start / PIXELS_PER_METER
            d = self.difficulty(m)
            zi = zone_index(m)

            if m >= GOAL_METERS:
                if not self.sun_spawned:
                    self.sun_spawned = True
                    self.sun_rect = pygame.Rect(WIDTH // 2 - 140, int(self.highest_y - 230), 280, 280)
                self.highest_y -= 200
                break

            gap = random.randint(78 + int(d * 12), 98 + int(d * 24))
            self.highest_y -= gap
            self.big_cd -= gap
            width = PLAT_W - int(d * 14)
            x = random.randint(16, WIDTH - width - 16)
            ptype = self._platform_type(m)
            plat = Platform(x, self.highest_y, ptype, m >= ZONES[5][0], width)
            self.platforms.append(plat)
            py = self.highest_y

            if ptype in ("normal", "moving", "ice", "spring", "boost"):
                r = random.random()
                if r < 0.30:
                    self.pickups.append(Pickup(x + width // 2 - 13, py - 34))
                elif r < 0.34:
                    self.pickups.append(Pickup(x + width // 2 - 14, py - 38, "gem"))
                elif r < 0.43:
                    kind = random.choices(["shield", "jetpack", "magnet", "star", "heart"], [0.28, 0.22, 0.22, 0.13, 0.15])[0]
                    ph = self.powerup_height(kind)
                    self.powerups.append(Powerup(x + width // 2 - 15, py - ph - 8, kind))
                elif m > 200 and r < 0.48 + 0.05 * d and ptype == "normal":
                    sx = x + 8 if random.random() < 0.5 else x + width - 52
                    self.hazards.append(Spike(sx, py - 20))
                elif ptype == "normal" and zi in (0, 1, 3) and m > 100 and r < 0.60:
                    self.hazards.append(Slime(plat.rect))
            elif ptype == "crumble" and random.random() < 0.35:
                self.pickups.append(Pickup(x + width // 2 - 13, py - 34))

            # пауки
            if zi in (1, 2) and random.random() < 0.09:
                self.hazards.append(Spider(random.randint(40, WIDTH - 80), py - 215))
            # сосульки под платформами
            if zi == 3 and ptype in ("normal", "ice") and random.random() < 0.22:
                self.hazards.append(Icicle(x + random.randint(14, width - 32), py + PLAT_H - 4))

            # летающие враги
            if m > 150 and random.random() < 0.12 + 0.06 * d:
                if zi <= 2 and random.random() < 0.55:
                    self.hazards.append(Bee(random.randint(30, WIDTH - 80), py - 70))
                else:
                    self.hazards.append(Bat(random.randint(30, WIDTH - 80), py - 45))

            # большие опасности, не часто
            if self.big_cd <= 0 and m > 600:
                pool = self.BIG_POOLS[zi]
                choice = random.choices(list(pool), list(pool.values()))[0]
                if choice == "saw":
                    self.hazards.append(Saw(py + gap // 2, 130 + d * 70))
                elif choice == "ghost":
                    self.hazards.append(Ghost(random.randint(20, WIDTH - 60), py - 70))
                elif choice == "ufo":
                    self.hazards.append(Ufo(random.randint(20, WIDTH - 90), py - 90))
                elif choice == "mine":
                    self.hazards.append(Mine(random.randint(30, WIDTH - 80), py - 70))
                elif choice == "asteroid":
                    self.hazards.append(Asteroid(random.randint(20, WIDTH - 80), py - 75))
                self.big_cd = random.uniform(520, 760) - d * 120

    @staticmethod
    def powerup_height(kind):
        if kind == "magnet":
            return magnet_img.get_height()
        return Powerup.SIZES[kind][1]

    # камни, метеориты и шары зависят от локации
    def spawn_events(self, dt, m):
        zi = zone_index(m)
        self.event_timer -= dt
        if self.event_timer > 0:
            return
        d = self.difficulty(m)
        delay = 2.0
        if zi == 2:  # горы
            self.hazards.append(Rockfall(380 + d * 140))
            self.audio.play("warn")
            delay = random.uniform(4.0, 6.0)
        elif zi in (5, 6):  # космос
            self.hazards.append(Meteor(440 + d * 200))
            self.audio.play("warn")
            delay = random.uniform(3.0, 5.0) - d * 1.2 - (0.8 if zi == 6 else 0.0)
        elif zi == 7:  # солнце
            self.hazards.append(Fireball(560 + d * 180))
            self.audio.play("warn")
            delay = random.uniform(2.6, 4.0)
        self.event_timer = max(1.2, delay)
