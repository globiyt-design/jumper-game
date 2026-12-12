# главный класс игры

import math
import random
import pygame
from . import savefile
from .audio import Audio
from .effects import FloatTexts, Particles
from .entities.items import Pickup
from .entities.platforms import Platform
from .entities.player import Player
from .helpers import rank_index, zone_index
from .resources import font_small, screen, sun_goal_img
from .settings import (
    BLACK,
    CYAN,
    DEBUG_OVERLAY_DEFAULT,
    DEBUG_PRINT_DEFAULT,
    GOAL_METERS,
    GOLD,
    HAZARD_NAMES,
    HEIGHT,
    JETPACK_TIME,
    JUMP_V,
    MAX_HEARTS,
    PIXELS_PER_METER,
    PLAT_W,
    RANKS,
    RED,
    START_HEARTS,
    STAR_TIME,
    WHITE,
    WIDTH,
    YELLOW,
    ZONES,
)
from .ui.hud import HudMixin
from .ui.menus import MenusMixin
from .ui.widgets import draw_text
from .world.background import Background
from .world.level import LevelMixin


# часть методов вынесена в другие файлы (level, menus, hud)
class Game(LevelMixin, MenusMixin, HudMixin):
    def __init__(self):
        self.save = savefile.load_save()
        self.audio = Audio(self.save["music_vol"], self.save["sfx_vol"])
        self.state = "MENU"
        self.auto_jump = bool(self.save["auto_jump"])
        self.debug_overlay = DEBUG_OVERLAY_DEFAULT
        self.debug_print = DEBUG_PRINT_DEFAULT
        self.running = True
        self.time = 0.0
        self.world = pygame.Surface((WIDTH, HEIGHT))
        self.bg = Background()
        self.player = Player()
        self.shake_time = 0.0
        self.shake_mag = 0
        self.menu_sel = 0
        self.shop_sel = 0
        self.set_tab = 0
        self.set_sel = 0
        self.msg, self.msg_color, self.msg_timer = "", WHITE, 0.0
        self.buttons = []  # прямоугольники кнопок для мыши
        self._reset_run_vars()
        self.audio.play_music("menu", 300)

    def _reset_run_vars(self):
        self.platforms, self.pickups, self.powerups = [], [], []
        self.hazards = []
        self.particles = Particles()
        self.texts = FloatTexts()
        self.climbed = 0.0
        self.run_coins = 0
        self.run_gems = 0
        self.bonus = 0
        self.stomps = 0
        self.air_jumps_used = 0
        self.best_combo = 0
        self.highest_y = HEIGHT - 60
        self.big_cd = 600.0
        self.sun_rect = pygame.Rect(WIDTH // 2 - 140, -1000, 280, 280)
        self.sun_spawned = False
        self.zone_text, self.zone_timer, self.last_zone = "", 0.0, -1
        self.rank_text, self.rank_timer, self.last_rank = "", 0.0, 0
        self.event_timer = 3.0
        self.committed = False
        self.death_reason = ""
        self.new_record = False
        self.won = False

    def reset_game(self):
        self.bg = Background()
        self.player = Player()
        up = self.save  # улучшения из магазина
        self.player.hearts = START_HEARTS + up["up_hearts"]
        self.player.max_air = 1 + up["up_jumps"]
        self.player.air_jumps = self.player.max_air
        self.player.shield = up["up_shield"] > 0
        self._reset_run_vars()
        self.platforms.append(Platform(WIDTH // 2 - PLAT_W // 2, HEIGHT - 55, "normal"))
        y = HEIGHT - 140
        while y > -200:
            x = random.randint(20, WIDTH - 130)
            self.platforms.append(Platform(x, y, "normal"))
            if random.random() < 0.35:
                self.pickups.append(Pickup(x + 42, y - 34))
            y -= random.randint(78, 102)
        self.highest_y = y
        self.last_zone = 0
        self.zone_text, self.zone_timer = ZONES[0][1], 2.6
        self.audio.play_music(ZONES[0][2], 700)

    @property
    def meters(self):
        return int(self.climbed / PIXELS_PER_METER)

    @property
    def run_total_coins(self):
        return self.run_coins + self.run_gems * 5

    @property
    def score(self):
        return self.meters + self.bonus

    def difficulty(self, meters=None):
        m = self.meters if meters is None else meters
        return min(1.0, m / GOAL_METERS)

    JUMP_KEYS = (pygame.K_SPACE, pygame.K_w, pygame.K_UP)

    def handle_event(self, event):
        t = event.type
        if t == pygame.QUIT:
            self.quit()
            return
        if t == pygame.KEYUP:
            if self.state == "PLAY" and event.key in self.JUMP_KEYS:
                self.player.cut_jump()
            return
        if t == pygame.MOUSEMOTION:
            self.mouse_move(event.pos)
            return
        if t == pygame.MOUSEBUTTONDOWN:
            if getattr(event, "button", 1) == 1:
                self.mouse_click(event.pos)
            return
        if t != pygame.KEYDOWN:
            return
        key = event.key
        if key == pygame.K_m:
            self.audio.toggle_mute()
        elif key == pygame.K_F3:
            self.debug_overlay = not self.debug_overlay
        elif key == pygame.K_F4:
            self.debug_print = not self.debug_print

        st = self.state
        if st == "MENU":
            self.key_menu(key)
        elif st == "SHOP":
            self.key_shop(key)
        elif st == "SETTINGS":
            self.key_settings(key)
        elif st in ("GAMEOVER", "WIN"):
            if key in self.OK_KEYS:
                self.start_game()
            elif key == pygame.K_ESCAPE:
                self.go_menu()
        elif st == "PLAY":
            if key in self.JUMP_KEYS:
                self._after_jump(self.player.jump())
            elif key in (pygame.K_p, pygame.K_ESCAPE):
                self.state = "PAUSE"
                self.audio.play("pause")
                self.audio.set_music_volume(self.audio.music_volume * 0.3)
        elif st == "PAUSE":
            if key in (pygame.K_p, pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN):
                self.state = "PLAY"
                self.audio.play("pause")
                self.audio.set_music_volume()
            elif key == pygame.K_q:
                self.commit_run()
                self.go_menu()

    def _after_jump(self, res):
        p = self.player
        if res == "ground":
            self.audio.play("jump")
            self.particles.burst(p.rect.centerx, p.rect.bottom, (230, 230, 240), 6, 120, 0.3, 3, 200, up=True)
        elif res == "air":
            self.audio.play("djump")
            self.air_jumps_used += 1
            self.particles.burst(p.rect.centerx, p.rect.bottom, CYAN, 10, 160, 0.35, 3, 100)

    def quit(self):
        self.commit_run()
        self.running = False

    def commit_run(self):
        if self.committed or not self.platforms:
            return
        self.committed = True
        s = self.save
        if self.meters > s["best_meters"]:
            s["best_meters"] = self.meters
        if self.score > s["best_score"]:
            s["best_score"] = self.score
            self.new_record = True
        s["coins"] += self.run_total_coins
        if self.won:
            s["wins"] += 1
            s["best_meters"] = max(s["best_meters"], GOAL_METERS)
        savefile.write_save(s)

    def die(self, reason):
        if self.state != "PLAY":
            return
        self.death_reason = HAZARD_NAMES.get(reason, "Игра окончена")
        self.state = "GAMEOVER"
        p = self.player
        self.particles.burst(p.rect.centerx, p.rect.centery, WHITE, 24, 320, 0.8, 4, 600)
        self.shake_time, self.shake_mag = 0.4, 7
        self.audio.stop_music(500)
        self.audio.play("hit")
        self.audio.play("gameover")
        self.commit_run()

    def win(self):
        if self.state != "PLAY":
            return
        self.won = True
        self.state = "WIN"
        self.audio.stop_music(500)
        self.audio.play("win")
        self.commit_run()

    # цели для экрана в конце
    def goals(self):
        return [
            ("Подняться на 1000 м", self.meters >= 1000),
            ("Собрать 25 монет за забег", self.run_coins >= 25),
            ("Сбить 5 врагов", self.stomps >= 5),
            ("Сделать 20 двойных прыжков", self.air_jumps_used >= 20),
            ("Достичь Солнца", self.won),
        ]

    def update(self, dt, keys):
        self.time += dt
        if self.msg_timer > 0:
            self.msg_timer -= dt
        if self.state in ("MENU", "SHOP", "SETTINGS", "GAMEOVER", "WIN"):
            demo = (math.sin(self.time * 0.15) * 0.5 + 0.5) * GOAL_METERS
            self.bg.update(dt, demo)
            self.particles.update(dt)
        if self.state == "PLAY":
            self.update_play(dt, keys)
        if self.shake_time > 0:
            self.shake_time -= dt

    def update_play(self, dt, keys):
        p = self.player
        self.bg.update(dt, self.meters)

        for pl in self.platforms:
            pl.update(dt)
        if p.grounded and p.platform is not None and p.platform.dx:
            p.fx += p.platform.dx
            p.rect.x = int(p.fx)
        if p.platform is not None and not p.platform.solid():
            p.platform = None

        p.update(dt, keys)

        # держим прыжок - прыгаем сразу
        if (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]) and p.grounded:
            self._after_jump(p.jump())

        self.collide_platforms()

        # камера
        camera_line = int(HEIGHT * 0.38)
        if p.rect.y < camera_line:
            shift = camera_line - p.rect.y
            p.set_y(camera_line)
            self.climbed += shift
            self.highest_y += shift
            if self.sun_spawned:
                self.sun_rect.y += shift
            for group in (self.platforms, self.pickups, self.powerups, self.hazards):
                for obj in group:
                    obj.scroll(shift)
            self.particles.scroll(shift)
            self.texts.scroll(shift)

        m = self.meters
        zi = zone_index(m)
        if zi != self.last_zone:
            self.last_zone = zi
            self.zone_text, self.zone_timer = ZONES[zi][1], 2.6
            self.audio.play_music(ZONES[zi][2], 1400)
            if zi > 0:
                self.shake_time, self.shake_mag = 0.3, 3
                self.particles.burst(WIDTH // 2, HEIGHT // 3, GOLD, 24, 300, 0.7, 4, 0)
        self.zone_timer = max(0.0, self.zone_timer - dt)
        self.rank_timer = max(0.0, self.rank_timer - dt)
        ri = rank_index(self.score)
        if ri > self.last_rank:
            self.last_rank = ri
            self.rank_text, self.rank_timer = RANKS[ri][1], 2.8
            self.audio.play("rank")

        self.spawn_above(-150)
        self.spawn_events(dt, m)

        self.platforms = [pl for pl in self.platforms if pl.rect.top < HEIGHT + 60 and not pl.gone]
        self.update_items(dt)
        self.update_hazards(dt)

        if p.jetpack_timer > 0:
            self.particles.trail(p.rect.centerx, p.rect.bottom, (255, 170, 60))
        if p.star_timer > 0:
            self.particles.trail(p.rect.centerx, p.rect.centery, random.choice([(255, 215, 60), (255, 120, 200), (120, 230, 255)]), 4, 0.35)
        self.particles.update(dt)
        self.texts.update(dt)

        if self.sun_spawned and p.rect.colliderect(self.sun_rect.inflate(-55, -55)):
            self.win()
            return

        if p.rect.top > HEIGHT:
            if p.shield:
                p.shield = False
                p.rect.bottom = HEIGHT - 6
                p.set_y(p.rect.y)
                p.vy = -980.0
                p.invuln = 1.2
                p.grounded, p.can_cut, p.coyote = False, False, 0.0
                self.audio.play("spring")
                self.particles.burst(p.rect.centerx, HEIGHT - 10, CYAN, 16, 260, 0.5, 3, 200, up=True)
            elif p.hearts > 1:
                p.hearts -= 1
                p.rect.bottom = HEIGHT - 6
                p.set_y(p.rect.y)
                p.vy = -1150.0
                p.invuln = 2.0
                p.grounded, p.can_cut, p.coyote = False, False, 0.0
                self.audio.play("hit")
                self.shake_time, self.shake_mag = 0.2, 4
                self.texts.add("-1 сердце", p.rect.centerx, HEIGHT - 80, RED)
                self.particles.burst(p.rect.centerx, HEIGHT - 10, RED, 16, 260, 0.5, 3, 200, up=True)
            else:
                self.die("fall")

        if self.debug_print:
            print("x =", p.rect.x, "y =", p.rect.y, "vx =", int(p.vx), "vy =", int(p.vy))

    def collide_platforms(self):
        p = self.player
        p.grounded = False
        p.on_ice = False
        p.platform = None if p.vy < 0 else p.platform
        if p.vy < 0 or p.jetpack_timer > 0:
            return
        for pl in self.platforms:
            if not pl.solid():
                continue
            if (
                p.prev_bottom <= pl.rect.top + 12
                and p.rect.bottom >= pl.rect.top
                and p.rect.right > pl.rect.left + 10
                and p.rect.left < pl.rect.right - 10
            ):
                p.rect.bottom = pl.rect.top
                p.set_y(p.rect.y)
                p.grounded = True
                p.platform = pl
                p.air_jumps = p.max_air
                p.combo = 0
                pl.on_land()
                if pl.type == "mushroom":
                    p.vy, p.grounded, p.can_cut, p.coyote = -1150.0, False, False, 0.0
                    self.audio.play("spring")
                    self.particles.burst(p.rect.centerx, p.rect.bottom, (255, 130, 160), 14, 220, 0.5, 3, 250, up=True)
                elif pl.type == "spring":
                    p.vy, p.grounded, p.can_cut, p.coyote = -1060.0, False, False, 0.0
                    self.audio.play("spring")
                    self.particles.burst(p.rect.centerx, p.rect.bottom, (120, 255, 150), 10, 200, 0.4, 3, 300, up=True)
                elif pl.type == "boost":
                    p.vy, p.grounded, p.can_cut, p.coyote = -1320.0, False, False, 0.0
                    self.audio.play("power")
                    self.particles.burst(p.rect.centerx, p.rect.bottom, (255, 190, 60), 14, 260, 0.5, 3, 200, up=True)
                elif self.auto_jump:
                    p.vy, p.grounded, p.can_cut, p.coyote = -670.0, False, False, 0.0
                    self.audio.play("jump")
                else:
                    p.vy = 0.0
                    p.on_ice = pl.type == "ice"
                if p.jump_buffer > 0 and p.grounded:
                    p.jump_buffer = 0.0
                    self._after_jump(p.jump())
                break

    def update_items(self, dt):
        p = self.player
        for c in self.pickups[:]:
            c.update(dt)
            if p.magnet_timer > 0 and math.hypot(c.rect.centerx - p.rect.centerx, c.rect.centery - p.rect.centery) < 190:
                c.pull_to(p.rect.centerx, p.rect.centery, dt)
            if p.rect.colliderect(c.rect):
                self.pickups.remove(c)
                if c.kind == "coin":
                    self.run_coins += 1
                    self.bonus += 5
                    self.audio.play("coin")
                    self.particles.burst(c.rect.centerx, c.rect.centery, YELLOW, 6, 140, 0.35, 2, 0)
                else:
                    self.run_gems += 1
                    self.bonus += 25
                    self.audio.play("gem")
                    self.texts.add("+25", c.rect.centerx, c.rect.y, CYAN)
                    self.particles.burst(c.rect.centerx, c.rect.centery, CYAN, 12, 200, 0.5, 3, 0)
            elif c.rect.top > HEIGHT + 50:
                self.pickups.remove(c)

        for pw in self.powerups[:]:
            pw.update(dt)
            if p.rect.colliderect(pw.rect):
                self.powerups.remove(pw)
                if pw.kind == "shield":
                    p.shield = True
                elif pw.kind == "jetpack":
                    p.jetpack_timer = JETPACK_TIME + 0.7 * self.save["up_jetpack"]
                    p.invuln = max(p.invuln, 0.3)
                elif pw.kind == "star":
                    p.star_timer = STAR_TIME + 1.5 * self.save["up_star"]
                elif pw.kind == "heart":
                    if p.hearts < MAX_HEARTS:
                        p.hearts += 1
                        self.texts.add("+1 сердце", pw.rect.centerx, pw.rect.y, RED)
                    else:
                        self.bonus += 50
                        self.texts.add("+50", pw.rect.centerx, pw.rect.y, YELLOW)
                else:
                    p.magnet_timer = 7.0 + 2.5 * self.save["up_magnet"]
                self.audio.play({"magnet": "magnet", "star": "star", "heart": "heart"}.get(pw.kind, "power"))
                self.particles.burst(pw.rect.centerx, pw.rect.centery, WHITE, 12, 220, 0.5, 3, 0)
            elif pw.rect.top > HEIGHT + 50:
                self.powerups.remove(pw)

    def update_hazards(self, dt):
        p = self.player
        for h in self.hazards[:]:
            h.update(dt, self)
            if h.offscreen():
                self.hazards.remove(h)
                continue
            hit = False
            hb = p.rect.inflate(-6, -4)
            for r in h.hit_rects():
                if hb.colliderect(r):
                    hit = True
                    break
            if not hit:
                continue
            # звезда сбивает врагов
            if p.star_timer > 0 and h.pops_on_shield:
                self.smash(h)
                continue
            stomp_ok = h.stompable and p.vy > 0 and p.rect.bottom <= h.rect.centery + 8 and p.jetpack_timer <= 0
            if stomp_ok:
                self.hazards.remove(h)
                p.vy, p.can_cut, p.coyote = JUMP_V, False, 0.0
                p.air_jumps = p.max_air
                p.combo += 1
                self.stomps += 1
                self.best_combo = max(self.best_combo, p.combo)
                pts = 30 * p.combo
                self.bonus += pts
                self.texts.add(f"+{pts}" + (f" x{p.combo}" if p.combo > 1 else ""), h.rect.centerx, h.rect.y, YELLOW)
                self.particles.burst(h.rect.centerx, h.rect.centery, (170, 90, 210), 14, 240, 0.5, 3, 300)
                self.audio.play("stomp")
            elif p.jetpack_timer > 0 or p.invuln > 0 or p.star_timer > 0:
                continue  # неуязвимость
            elif p.shield:
                p.shield = False
                p.invuln = 1.4
                if h.pops_on_shield:
                    self.hazards.remove(h)
                self.particles.burst(p.rect.centerx, p.rect.centery, CYAN, 18, 280, 0.5, 3, 100)
                self.shake_time, self.shake_mag = 0.15, 3
                self.audio.play("hit")
            elif p.hearts > 1:
                p.hearts -= 1
                p.invuln = 2.2
                p.vy, p.can_cut, p.coyote = -560.0, False, 0.0
                p.grounded = False
                if h.pops_on_shield:
                    self.hazards.remove(h)
                self.texts.add("-1 сердце", p.rect.centerx, p.rect.y - 10, RED)
                self.particles.burst(p.rect.centerx, p.rect.centery, RED, 16, 260, 0.5, 3, 200)
                self.shake_time, self.shake_mag = 0.2, 4
                self.audio.play("hit")
            else:
                self.die(h.kind)
                return

    # сбить врага
    def smash(self, h):
        self.hazards.remove(h)
        self.stomps += 1
        self.bonus += 20
        self.texts.add("+20", h.rect.centerx, h.rect.y, YELLOW)
        self.particles.burst(h.rect.centerx, h.rect.centery, (255, 200, 90), 14, 260, 0.5, 3, 300)
        self.audio.play("stomp")

    def draw(self):
        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "SHOP":
            self.draw_shop()
        elif self.state == "SETTINGS":
            self.draw_settings()
        elif self.state in ("PLAY", "PAUSE"):
            self.draw_world()
            self.draw_hud()
            if self.state == "PAUSE":
                self.draw_pause()
        elif self.state == "GAMEOVER":
            self.draw_world(show_player=False)
            self.draw_results(False)
        elif self.state == "WIN":
            self.draw_world(show_player=False)
            self.draw_results(True)
        if self.debug_overlay and self.state in ("PLAY", "PAUSE"):
            self.draw_debug()
        pygame.display.flip()

    def draw_world(self, show_player=True):
        w = self.world
        meters = self.meters
        if self.state == "WIN":
            meters = GOAL_METERS
        self.bg.draw(w, meters, self.time, self.climbed)
        if self.sun_spawned:
            glow_r = 148 + int(math.sin(self.time * 4) * 8)
            pygame.draw.circle(w, (255, 210, 60), self.sun_rect.center, glow_r, 4)
            w.blit(sun_goal_img, self.sun_rect.topleft)
            draw_text(w, font_small, "СОЛНЦЕ — ФИНИШ!", BLACK, self.sun_rect.centerx, self.sun_rect.centery - 10)
        for pl in self.platforms:
            pl.draw(w)
        for c in self.pickups:
            c.draw(w)
        for pw in self.powerups:
            pw.draw(w)
        for h in self.hazards:
            h.draw(w, self.time)
        p = self.player
        if self.state == "PLAY" and (p.vy < -900 or p.jetpack_timer > 0):
            for _ in range(16):
                lx, ly = random.randint(0, WIDTH), random.randint(0, HEIGHT)
                pygame.draw.line(w, (235, 245, 255), (lx, ly), (lx, ly + random.randint(30, 80)), 1)
        if show_player:
            self.player.draw(w)
        self.particles.draw(w)
        self.texts.draw(w)
        off = (0, 0)
        if self.shake_time > 0:
            mag = self.shake_mag
            off = (random.randint(-mag, mag), random.randint(-mag, mag))
        screen.fill(BLACK)
        screen.blit(w, off)
