# фон для локаций

import math
import random
import pygame
from ..helpers import clamp01, lerp_color
from ..resources import planet_sprites
from ..settings import HEIGHT, PIXELS_PER_METER, WHITE, WIDTH


# каждая локация рисуется по-своему
class Background:
    SKY_STOPS = [
        (0, (110, 198, 255), (210, 244, 255)),       # луга
        (850, (96, 178, 232), (190, 232, 235)),
        (1100, (14, 40, 46), (44, 92, 70)),          # тёмный лес
        (1950, (16, 44, 50), (50, 100, 76)),
        (2300, (82, 162, 240), (180, 224, 250)),     # горы
        (3100, (110, 170, 225), (210, 232, 248)),
        (3400, (160, 205, 238), (232, 244, 255)),    # ледяные пики
        (4300, (150, 196, 236), (226, 240, 255)),
        (4800, (42, 102, 200), (125, 185, 245)),     # небо
        (5400, (30, 70, 160), (90, 150, 230)),
        (6000, (14, 20, 52), (38, 58, 120)),         # космос
        (7000, (6, 8, 22), (16, 20, 48)),            # астероиды
        (8300, (10, 8, 24), (30, 18, 40)),
        (9000, (60, 18, 12), (200, 84, 20)),         # Солнце
        (10000, (80, 24, 10), (240, 120, 30)),
    ]

    def __init__(self):
        r = random.Random(5)
        self.stars = []
        for layer, count in enumerate((45, 35, 22)):
            for _ in range(count):
                self.stars.append((r.randint(0, WIDTH), r.randint(0, HEIGHT), layer, r.uniform(0, 6.28)))
        self.clouds_far = [{"x": r.uniform(0, WIDTH), "y": r.uniform(60, 600), "w": r.randint(50, 90), "spd": r.uniform(6, 12)} for _ in range(6)]
        self.clouds_near = [{"x": r.uniform(0, WIDTH), "y": r.uniform(40, 560), "w": r.randint(90, 150), "spd": r.uniform(14, 28)} for _ in range(6)]
        self.birds = [{"x": r.uniform(0, WIDTH), "y": r.uniform(120, 360), "spd": r.uniform(40, 70), "ph": r.uniform(0, 6)} for _ in range(5)]
        self.balloons = [{"x": 90, "meter": 4650, "col": (230, 70, 70)}, {"x": 360, "meter": 5150, "col": (250, 190, 50)}]
        self.asteroids = [{"x": r.randint(10, WIDTH - 40), "meter": 7000 + i * 140, "s": r.randint(16, 34)} for i in range(11)]
        self.planets = [
            {"type": "moon", "x": 340, "meter": 5900, "parallax": 0.35},
            {"type": "mars", "x": 65, "meter": 6500, "parallax": 0.40},
            {"type": "saturn", "x": 285, "meter": 7200, "parallax": 0.45},
            {"type": "neptune", "x": 70, "meter": 7900, "parallax": 0.50},
        ]
        self.snow = [[r.uniform(0, WIDTH), r.uniform(0, HEIGHT), r.uniform(30, 70), r.choice([1, 2, 2, 3]), r.uniform(0, 6.28)] for _ in range(70)]
        self.flies = [[r.uniform(0, WIDTH), r.uniform(0, HEIGHT), r.uniform(0, 6.28), r.uniform(0.6, 1.4)] for _ in range(24)]
        self.embers = []
        self.nebula = self._make_nebula(r)
        self.glow = self._make_glow()
        self.shooting = None
        self.shoot_timer = 3.0

    @staticmethod
    def _make_nebula(r):
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        palette = [(120, 60, 200), (50, 110, 220), (200, 70, 150), (60, 170, 190)]
        for i in range(6):
            cx, cy = r.randint(60, WIDTH - 60), r.randint(110, HEIGHT - 110)
            col = palette[i % len(palette)]
            for rad in range(110, 10, -10):
                a = int(4 + (110 - rad) * 0.55)
                pygame.draw.circle(surf, (col[0], col[1], col[2], a), (cx, cy), rad)
        return surf

    @staticmethod
    def _make_glow():
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for rad in range(520, 20, -20):
            a = int(8 + (520 - rad) * 0.18)
            pygame.draw.circle(surf, (255, 170, 50, min(a, 110)), (WIDTH // 2, -40), rad)
        return surf

    def sky_colors(self, meters):
        stops = self.SKY_STOPS
        for i in range(len(stops) - 1):
            m1, t1, b1 = stops[i]
            m2, t2, b2 = stops[i + 1]
            if m1 <= meters <= m2:
                t = (meters - m1) / (m2 - m1)
                return lerp_color(t1, t2, t), lerp_color(b1, b2, t)
        return stops[-1][1], stops[-1][2]

    def update(self, dt, meters=0):
        for lst in (self.clouds_far, self.clouds_near):
            for c in lst:
                c["x"] += c["spd"] * dt
                if c["x"] > WIDTH + 160:
                    c["x"] = -160
        for b in self.birds:
            b["x"] += b["spd"] * dt
            b["ph"] += dt * 9
            if b["x"] > WIDTH + 30:
                b["x"] = -30
        for f in self.snow:
            f[1] += f[2] * dt
            f[4] += dt
            f[0] += math.sin(f[4]) * 14 * dt
            if f[1] > HEIGHT + 5:
                f[0], f[1] = random.uniform(0, WIDTH), -5.0
        if meters > 8200 and len(self.embers) < 40 and random.random() < 0.5:
            self.embers.append([random.uniform(0, WIDTH), HEIGHT + 6, random.uniform(20, 60), random.uniform(-15, 15), random.uniform(1, 3)])
        for e in self.embers[:]:
            e[1] -= e[2] * dt
            e[0] += e[3] * dt
            if e[1] < -10:
                self.embers.remove(e)
        if 5400 < meters < 8400:
            self.shoot_timer -= dt
            if self.shoot_timer <= 0 and self.shooting is None:
                self.shooting = [random.randint(100, WIDTH), random.randint(40, 300), 0.0]
                self.shoot_timer = random.uniform(3, 7)
        if self.shooting:
            self.shooting[2] += dt
            if self.shooting[2] > 0.7:
                self.shooting = None

    def _gradient(self, surf, top, bot):
        step = 8
        for y in range(0, HEIGHT, step):
            pygame.draw.rect(surf, lerp_color(top, bot, y / HEIGHT), (0, y, WIDTH, step))

    @staticmethod
    def _cloud_alpha(m):
        a = 0.0
        if 350 < m < 1100:
            a = max(a, clamp01((m - 350) / 450.0) * clamp01((1100 - m) / 200.0))
        if 3900 < m < 5900:
            a = max(a, clamp01((m - 3900) / 500.0) * clamp01((5900 - m) / 500.0))
        return int(210 * a)

    # куст из кружков
    @staticmethod
    def _leaf_blob(layer, cx, cy, r, base, light, dark):
        parts = ((0, 0, 1.0), (-0.75, 0.2, 0.72), (0.75, 0.15, 0.78), (-0.35, -0.55, 0.66), (0.4, -0.6, 0.62), (0.05, 0.55, 0.66))
        for dx, dy, k in parts:
            pygame.draw.circle(layer, dark, (int(cx + dx * r), int(cy + dy * r + r * 0.16)), int(r * k))
        for dx, dy, k in parts:
            pygame.draw.circle(layer, base, (int(cx + dx * r), int(cy + dy * r)), int(r * k))
        for dx, dy, k in parts:
            pygame.draw.circle(layer, light, (int(cx + dx * r - r * 0.18), int(cy + dy * r - r * 0.26)), max(2, int(r * k * 0.34)))

    # деревья со стволами и ветками
    def _trees(self, layer, trunks, width, bark, bark_dark, leaf, leaf_hi, leaf_dark, par, period, climbed, r):
        off = (climbed * par) % period
        for ti, x in enumerate(trunks):
            pygame.draw.rect(layer, bark, (x - width // 2, 0, width, HEIGHT))
            shade = max(3, width // 4)
            pygame.draw.rect(layer, bark_dark, (x + width // 2 - shade, 0, shade, HEIGHT))
            for j in range(2):
                lx = x - width // 3 + j * (width // 3)
                pygame.draw.line(layer, bark_dark, (lx, 0), (lx, HEIGHT), 1)
            for k in range(-1, HEIGHT // period + 2):
                by = k * period + off + (ti * 131) % period
                side = 1 if (ti + k) % 2 == 0 else -1
                ex = x + side * (width // 2 + 40 + (ti * 17) % 24)
                ey = by - 40
                pygame.draw.line(layer, bark, (x, by), (ex, ey), max(5, width // 4))
                pygame.draw.ellipse(layer, bark_dark, (x - width // 4, by - 8, width // 2, 16))
                self._leaf_blob(layer, ex, ey, r, leaf, leaf_hi, leaf_dark)

    # лианы
    @staticmethod
    def _vines(layer, t, climbed):
        off = int(climbed * 0.3) % 380
        for vi, vx in enumerate((64, 118, 362, 416)):
            for k in range(-1, 3):
                y0 = k * 380 + off + (vi * 90) % 380
                Background._leaf_blob(layer, vx, y0, 13, (24, 70, 44), (40, 98, 58), (14, 44, 30))
                for j in range(0, 150, 7):
                    x = vx + math.sin(t * 1.1 + vi + j * 0.05) * 5 * (j / 150.0)
                    pygame.draw.circle(layer, (26, 86, 50), (int(x), y0 + 10 + j), 2)
                    if j % 28 == 0:
                        pygame.draw.circle(layer, (44, 118, 66), (int(x) + 3, y0 + 10 + j), 4)

    def _forest(self, surf, m, t, climbed):
        a = clamp01((m - 850) / 300.0) * clamp01((2250 - m) / 300.0)
        if a <= 0.02:
            return
        W, H = WIDTH, HEIGHT
        # лучи света
        rays = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(4):
            x0 = -40 + i * 140 + math.sin(t * 0.3 + i) * 14
            k = 0.5 + 0.5 * math.sin(t * 0.5 + i * 1.7)
            pygame.draw.polygon(rays, (235, 245, 170, int(22 + 18 * k)), [(x0, 0), (x0 + 70, 0), (x0 - 150, H), (x0 - 220, H)])
        rays.set_alpha(int(255 * a))
        surf.blit(rays, (0, 0))
        # дальние деревья
        far = pygame.Surface((W, H), pygame.SRCALPHA)
        self._trees(far, (70, 200, 330, 450), 40, (38, 82, 70), (28, 62, 54), (46, 104, 80), (66, 130, 96), (34, 80, 62), 0.08, 560, climbed, 44)
        far.set_alpha(int(150 * a))
        surf.blit(far, (0, 0))
        # средние деревья
        mid = pygame.Surface((W, H), pygame.SRCALPHA)
        self._trees(mid, (20, 150, 270, 400), 30, (24, 56, 46), (16, 40, 34), (30, 80, 58), (46, 104, 70), (22, 60, 44), 0.18, 480, climbed, 50)
        mid.set_alpha(int(235 * a))
        surf.blit(mid, (0, 0))
        # туман
        fog = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(3):
            fy = (i * 260 + climbed * 0.06 + math.sin(t * 0.3 + i) * 10) % (H + 120) - 60
            fx = (t * 8 * (1 + i * 0.3) + i * 170) % (W + 400) - 200
            pygame.draw.ellipse(fog, (190, 225, 190, 34), (fx, fy, 400, 70))
        fog.set_alpha(int(255 * a))
        surf.blit(fog, (0, 0))
        # ближние стволы
        near = pygame.Surface((W, H), pygame.SRCALPHA)
        self._trees(near, (-14, W + 14), 96, (14, 34, 28), (8, 22, 18), (20, 58, 40), (34, 84, 52), (12, 40, 28), 0.3, 420, climbed, 56)
        self._vines(near, t, climbed)
        near.set_alpha(int(255 * a))
        surf.blit(near, (0, 0))
        # светлячки и грибы
        light = pygame.Surface((W, H), pygame.SRCALPHA)
        moff = int(climbed * 0.3) % 260
        for j in range(-1, 4):
            for side, mx in ((0, 36), (1, W - 36)):
                my = j * 260 + moff + side * 120
                col = (120, 230, 255) if (j + side) % 2 == 0 else (255, 130, 190)
                for rad, al in ((24, 14), (18, 26), (12, 44)):  # мягкое свечение
                    pygame.draw.circle(light, (col[0], col[1], col[2], al), (mx, my - 4), rad)
                pygame.draw.rect(light, (230, 225, 210, 255), (mx - 2, my - 2, 4, 9))
                pygame.draw.ellipse(light, (col[0], col[1], col[2], 255), (mx - 11, my - 10, 22, 12))
                pygame.draw.circle(light, (255, 255, 255, 255), (mx - 4, my - 6), 2)
        for fx, fy, ph, sp in self.flies:
            x = fx + math.sin(t * sp + ph) * 30
            y = (fy + climbed * 0.15 + math.cos(t * sp * 0.7 + ph) * 20) % H
            glow = 0.5 + 0.5 * math.sin(t * 3 + ph)
            pygame.draw.circle(light, (255, 240, 130, int(60 * glow)), (int(x), int(y)), 6)
            pygame.draw.circle(light, (255, 244, 160, 255), (int(x), int(y)), 2)
        light.set_alpha(int(255 * a))
        surf.blit(light, (0, 0))

    def _aurora(self, surf, m, t):
        a = clamp01((m - 2800) / 500.0) * clamp01((4700 - m) / 500.0)
        if a <= 0.02:
            return
        layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for i, col in enumerate(((80, 255, 170), (160, 120, 255), (80, 200, 255))):
            top, bot = [], []
            for x in range(0, WIDTH + 41, 40):
                y = 90 + i * 55 + math.sin(t * 0.5 + x * 0.012 + i * 2.0) * 26
                top.append((x, y))
                bot.append((x, y + 60 + math.sin(t * 0.7 + x * 0.02 + i) * 12))
            pygame.draw.polygon(layer, (col[0], col[1], col[2], 85), top + bot[::-1])
        layer.set_alpha(int(255 * a))
        surf.blit(layer, (0, 0))

    def _snow(self, surf, m):
        a = clamp01((m - 2900) / 400.0) * clamp01((4600 - m) / 400.0)
        if a <= 0.02:
            return
        layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for x, y, _sp, size, _ph in self.snow:
            pygame.draw.circle(layer, (255, 255, 255, 255), (int(x), int(y)), size)
        layer.set_alpha(int(255 * a))
        surf.blit(layer, (0, 0))

    def draw(self, surf, meters, t, climbed=None):
        if climbed is None:
            climbed = meters * PIXELS_PER_METER
        top, bot = self.sky_colors(meters)
        self._gradient(surf, top, bot)

        # звезды
        if meters > 4900:
            alpha = min(1.0, (meters - 4900) / 1000)
            for sx, sy, layer, ph in self.stars:
                f = (0.015, 0.04, 0.09)[layer]
                y = int((sy + climbed * f) % HEIGHT)
                tw = 0.65 + 0.35 * math.sin(t * 3 + ph)
                b = int(255 * alpha * tw * (0.55 + 0.2 * layer))
                pygame.draw.circle(surf, (b, b, min(255, b + 15)), (sx, y), 1 + (layer == 2))

        # туманность
        if meters > 5800:
            a = int(min(1.0, (meters - 5800) / 800) * 190)
            self.nebula.set_alpha(a)
            ny = int(climbed * 0.03) % HEIGHT
            surf.blit(self.nebula, (0, ny))
            surf.blit(self.nebula, (0, ny - HEIGHT))

        # солнце и лучи
        if meters > 7800:
            g = min(1.0, (meters - 7800) / 1700)
            self.glow.set_alpha(int(255 * g))
            surf.blit(self.glow, (0, 0))
            rays = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for i in range(9):
                ang = t * 0.15 + i * (math.pi * 2 / 9)
                p1 = (WIDTH // 2, -40)
                p2 = (WIDTH // 2 + math.cos(ang) * 900, -40 + math.sin(ang) * 900)
                p3 = (WIDTH // 2 + math.cos(ang + 0.13) * 900, -40 + math.sin(ang + 0.13) * 900)
                pygame.draw.polygon(rays, (255, 210, 90, int(34 * g)), [p1, p2, p3])
            surf.blit(rays, (0, 0))

        # планеты
        for p in self.planets:
            sy = HEIGHT * 0.45 - (p["meter"] - meters) * PIXELS_PER_METER * p["parallax"]
            if -160 < sy < HEIGHT + 160:
                surf.blit(planet_sprites[p["type"]], (p["x"], int(sy)))

        # астероиды
        if 6800 < meters < 8600:
            for a in self.asteroids:
                sy = HEIGHT * 0.5 - (a["meter"] - meters) * PIXELS_PER_METER * 0.3
                if -40 < sy < HEIGHT + 40:
                    s = a["s"]
                    pygame.draw.ellipse(surf, (96, 92, 104), (a["x"], int(sy), s, int(s * 0.8)))
                    pygame.draw.ellipse(surf, (70, 66, 78), (a["x"] + s // 4, int(sy) + s // 5, s // 3, s // 4))

        if self.shooting:
            x, y, tm = self.shooting
            k = tm / 0.7
            hx, hy = x - k * 160, y + k * 90
            pygame.draw.line(surf, (255, 255, 255), (hx, hy), (hx + 40, hy - 22), 2)
            pygame.draw.circle(surf, (255, 255, 255), (int(hx), int(hy)), 2)

        # шары
        if 4300 < meters < 5700:
            for b in self.balloons:
                sy = HEIGHT * 0.45 - (b["meter"] - meters) * PIXELS_PER_METER * 0.28
                if -120 < sy < HEIGHT + 60:
                    bx = int(b["x"] + math.sin(t * 0.6 + b["meter"]) * 10)
                    by = int(sy)
                    pygame.draw.ellipse(surf, b["col"], (bx - 22, by - 30, 44, 54))
                    pygame.draw.ellipse(surf, WHITE, (bx - 7, by - 30, 14, 54), 3)
                    pygame.draw.line(surf, (60, 40, 30), (bx - 12, by + 20), (bx - 7, by + 34), 2)
                    pygame.draw.line(surf, (60, 40, 30), (bx + 12, by + 20), (bx + 7, by + 34), 2)
                    pygame.draw.rect(surf, (140, 90, 50), (bx - 9, by + 34, 18, 12))

        # облака
        ca = self._cloud_alpha(meters)
        if ca > 10:
            cs = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for lst, a_mul, h in ((self.clouds_far, 0.55, 22), (self.clouds_near, 1.0, 34)):
                for c in lst:
                    cx, cy, cw = int(c["x"]), int(c["y"]), c["w"]
                    col = (255, 255, 255, int(ca * a_mul))
                    pygame.draw.ellipse(cs, col, (cx, cy, cw, h))
                    pygame.draw.ellipse(cs, col, (cx + cw // 6, cy - h // 2, int(cw * 0.62), h))
                    pygame.draw.ellipse(cs, col, (cx + cw // 2, cy - h // 3, int(cw * 0.4), h))
            surf.blit(cs, (0, 0))

        # сияние
        self._aurora(surf, meters, t)

        # горы
        if 1850 < meters < 3900:
            m_off = 0.0
            if meters < 2300:
                m_off = (2300 - meters) * 0.6
            elif meters > 3300:
                m_off = (meters - 3300) * 0.55
            base_y = HEIGHT - 50 + m_off
            ice_t = clamp01((meters - 2700) / 600.0)
            c_far = lerp_color((128, 148, 186), (190, 215, 240), ice_t)
            c_back = lerp_color((92, 114, 148), (160, 190, 225), ice_t)
            c_front = lerp_color((66, 86, 118), (130, 165, 205), ice_t)
            if base_y < HEIGHT + 260:
                far = [(0, base_y - 60), (80, base_y - 240), (190, base_y - 120), (300, base_y - 270), (410, base_y - 140), (480, base_y - 210), (480, HEIGHT + 300), (0, HEIGHT + 300)]
                pygame.draw.polygon(surf, c_far, far)
                back = [(0, base_y), (70, base_y - 190), (165, base_y - 75), (275, base_y - 230), (390, base_y - 95), (480, base_y - 180), (480, HEIGHT + 300), (0, HEIGHT + 300)]
                pygame.draw.polygon(surf, c_back, back)
                front = [(0, base_y + 30), (110, base_y - 150), (220, base_y - 40), (340, base_y - 175), (480, base_y - 30), (480, HEIGHT + 300), (0, HEIGHT + 300)]
                pygame.draw.polygon(surf, c_front, front)
                for px, py in ((110, base_y - 150), (340, base_y - 175)):
                    pygame.draw.polygon(surf, (240, 248, 255), [(px, py), (px - 24, py + 42), (px + 2, py + 50), (px + 22, py + 42)])
                fog = pygame.Surface((WIDTH, 50), pygame.SRCALPHA)
                fog.fill((235, 245, 255, 70))
                surf.blit(fog, (0, int(base_y - 30)))

        # снег
        self._snow(surf, meters)

        # лес
        self._forest(surf, meters, t, climbed)

        # луга
        if meters < 1100:
            hill_y = HEIGHT - 75 + meters * 0.75
            if hill_y < HEIGHT + 200:
                pygame.draw.ellipse(surf, (82, 184, 86), (-70, int(hill_y), 340, 170))
                pygame.draw.ellipse(surf, (64, 166, 72), (190, int(hill_y + 15), 360, 170))
                pygame.draw.rect(surf, (52, 146, 62), (0, int(hill_y + 65), WIDTH, 250))
                for tx, ty in ((38, 28), (92, 42), (352, 36), (420, 26), (452, 48)):
                    y0 = int(hill_y + ty)
                    pygame.draw.rect(surf, (96, 64, 40), (tx - 3, y0 + 18, 6, 12))
                    pygame.draw.polygon(surf, (30, 110, 56), [(tx, y0 - 8), (tx - 15, y0 + 20), (tx + 15, y0 + 20)])
                    pygame.draw.polygon(surf, (40, 130, 66), [(tx, y0 - 20), (tx - 11, y0 + 4), (tx + 11, y0 + 4)])
            if meters < 900:
                for b in self.birds:
                    by = b["y"] + meters * 0.4
                    wing = math.sin(b["ph"]) * 5
                    pygame.draw.lines(surf, (40, 50, 70), False, [(b["x"] - 8, by - wing), (b["x"], by), (b["x"] + 8, by - wing)], 2)

        # искры
        for e in self.embers:
            pygame.draw.circle(surf, (255, 190, 80), (int(e[0]), int(e[1])), int(e[4]))
