# меню, магазин, настройки

import math
import pygame
from .. import savefile
from ..helpers import rank_index
from ..resources import (
    coin_frames,
    font_big,
    font_med,
    font_small,
    font_tiny,
    font_title,
    screen,
)
from ..settings import GOAL_METERS, GOLD, GREEN, GREY, RANKS, RED, WHITE, WIDTH, YELLOW
from .content import CONTROLS, HOW_TO_PLAY, SHOP_ITEMS
from .widgets import draw_button, draw_panel, draw_text, wrap_text


class MenusMixin:
    MENU_ITEMS = [("play", "ИГРАТЬ"), ("shop", "МАГАЗИН"), ("settings", "НАСТРОЙКИ"), ("quit", "ВЫХОД")]

    SET_TABS = ["ОБЩИЕ", "КАК ИГРАТЬ", "УПРАВЛЕНИЕ", "ЗВАНИЯ"]

    UP_KEYS = (pygame.K_UP, pygame.K_w)

    DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)

    LEFT_KEYS = (pygame.K_LEFT, pygame.K_a)

    RIGHT_KEYS = (pygame.K_RIGHT, pygame.K_d)

    OK_KEYS = (pygame.K_RETURN, pygame.K_SPACE)

    def start_game(self):
        self.reset_game()
        self.state = "PLAY"

    def go_menu(self):
        self.state = "MENU"
        self.buttons = []
        self.audio.set_music_volume()
        self.audio.play_music("menu", 600)

    def activate_menu(self, name):
        if name == "play":
            self.start_game()
        elif name == "shop":
            self.state, self.shop_sel, self.msg_timer = "SHOP", 0, 0.0
        elif name == "settings":
            self.state, self.set_tab, self.set_sel = "SETTINGS", 0, 0
        elif name == "quit":
            self.quit()

    def key_menu(self, key):
        n = len(self.MENU_ITEMS)
        if key in self.UP_KEYS:
            self.menu_sel = (self.menu_sel - 1) % n
        elif key in self.DOWN_KEYS:
            self.menu_sel = (self.menu_sel + 1) % n
        elif key in self.OK_KEYS:
            self.activate_menu(self.MENU_ITEMS[self.menu_sel][0])

    def key_shop(self, key):
        n = len(SHOP_ITEMS)
        if key in self.UP_KEYS:
            self.shop_sel = (self.shop_sel - 1) % n
        elif key in self.DOWN_KEYS:
            self.shop_sel = (self.shop_sel + 1) % n
        elif key in self.OK_KEYS:
            self.buy(self.shop_sel)
        elif key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.state = "MENU"

    def key_settings(self, key):
        if key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.state = "MENU"
            return
        if key in (pygame.K_TAB, pygame.K_e):
            self.set_tab, self.set_sel = (self.set_tab + 1) % len(self.SET_TABS), 0
            return
        if key == pygame.K_q:
            self.set_tab, self.set_sel = (self.set_tab - 1) % len(self.SET_TABS), 0
            return
        if self.set_tab == 0:
            if key in self.UP_KEYS:
                self.set_sel = (self.set_sel - 1) % 4
            elif key in self.DOWN_KEYS:
                self.set_sel = (self.set_sel + 1) % 4
            elif key in self.LEFT_KEYS:
                self.adjust(self.set_sel, -1)
            elif key in self.RIGHT_KEYS:
                self.adjust(self.set_sel, 1)
            elif key in self.OK_KEYS:
                self.adjust(self.set_sel, 1)
        else:
            if key in self.LEFT_KEYS:
                self.set_tab = (self.set_tab - 1) % len(self.SET_TABS)
            elif key in self.RIGHT_KEYS:
                self.set_tab = (self.set_tab + 1) % len(self.SET_TABS)

    def mouse_move(self, pos):
        if self.state not in ("MENU", "SHOP", "SETTINGS"):
            return
        for rect, act in self.buttons:
            if rect.collidepoint(pos):
                if act[0] == "menu":
                    self.menu_sel = act[1]
                elif act[0] == "shop":
                    self.shop_sel = act[1]
                elif act[0] in ("adj", "toggle"):
                    self.set_sel = act[1]
                break

    def mouse_click(self, pos):
        if self.state not in ("MENU", "SHOP", "SETTINGS"):
            return
        for rect, act in self.buttons:
            if rect.collidepoint(pos):
                self.do_action(act)
                break

    def do_action(self, act):
        kind = act[0]
        if kind == "menu":
            self.menu_sel = act[1]
            self.activate_menu(self.MENU_ITEMS[act[1]][0])
        elif kind == "shop":
            self.shop_sel = act[1]
            self.buy(act[1])
        elif kind == "back":
            self.state = "MENU"
        elif kind == "tab":
            self.set_tab, self.set_sel = act[1], 0
        elif kind == "adj":
            self.set_sel = act[1]
            self.adjust(act[1], act[2])
        elif kind == "toggle":
            self.set_sel = act[1]
            self.adjust(act[1], 1)

    def buy(self, i):
        key, name, _icon, prices, _val = SHOP_ITEMS[i]
        lvl = self.save[key]
        if lvl >= len(prices):
            self.msg, self.msg_color = "Это улучшение уже на максимуме", GREY
        elif self.save["coins"] < prices[lvl]:
            self.msg, self.msg_color = f"Не хватает монет (нужно {prices[lvl]})", RED
        else:
            self.save["coins"] -= prices[lvl]
            self.save[key] = lvl + 1
            savefile.write_save(self.save)
            self.msg, self.msg_color = f"Куплено: {name}!", GREEN
            self.audio.play("power")
        self.msg_timer = 2.0

    def adjust(self, row, delta):
        sv = self.save
        if row == 0:
            sv["music_vol"] = max(0, min(10, sv["music_vol"] + delta))
            self.audio.set_levels(sv["music_vol"], sv["sfx_vol"])
        elif row == 1:
            sv["sfx_vol"] = max(0, min(10, sv["sfx_vol"] + delta))
            self.audio.set_levels(sv["music_vol"], sv["sfx_vol"])
            self.audio.play("coin")
        elif row == 2:
            self.auto_jump = not self.auto_jump
            sv["auto_jump"] = int(self.auto_jump)
        elif row == 3:
            self.audio.toggle_mute()
        savefile.write_save(sv)

    def _demo_bg(self):
        demo = (math.sin(self.time * 0.15) * 0.5 + 0.5) * GOAL_METERS
        self.bg.draw(screen, demo, self.time)

    def draw_menu(self):
        self._demo_bg()
        self.buttons = []
        draw_text(screen, font_title, "JUMPER", GOLD, WIDTH // 2 + 2, 112)
        draw_text(screen, font_title, "JUMPER", WHITE, WIDTH // 2, 110)
        for i, (_name, label) in enumerate(self.MENU_ITEMS):
            rect = pygame.Rect(100, 230 + i * 70, 280, 56)
            draw_button(screen, rect, label, i == self.menu_sel)
            self.buttons.append((rect, ("menu", i)))
        draw_panel(screen, pygame.Rect(100, 530, 280, 64), (96, 118, 170))
        draw_text(screen, font_small, f"Рекорд: {self.save['best_meters']} м", WHITE, WIDTH // 2, 538)
        draw_text(screen, font_small, f"Монеты: {self.save['coins']}", YELLOW, WIDTH // 2, 562)

    def draw_shop(self):
        self._demo_bg()
        self.buttons = []
        draw_panel(screen, pygame.Rect(14, 24, WIDTH - 28, 672), GOLD)
        draw_text(screen, font_big, "МАГАЗИН", GOLD, WIDTH // 2, 36)
        coin = pygame.transform.scale(coin_frames[0], (24, 24))
        txt = font_med.render(f"{self.save['coins']}", True, YELLOW)
        cx = WIDTH // 2 - (txt.get_width() + 30) // 2
        screen.blit(coin, (cx, 78))
        screen.blit(txt, (cx + 30, 78))
        y = 118
        for i, (key, name, icon, prices, val) in enumerate(SHOP_ITEMS):
            lvl = self.save[key]
            maxed = lvl >= len(prices)
            rect = pygame.Rect(26, y, WIDTH - 52, 72)
            sel = i == self.shop_sel
            pygame.draw.rect(screen, (62, 86, 142) if sel else (30, 40, 68), rect, border_radius=10)
            pygame.draw.rect(screen, GOLD if sel else (80, 100, 150), rect, width=3 if sel else 2, border_radius=10)
            screen.blit(icon, (rect.x + 14 + (40 - icon.get_width()) // 2, rect.centery - icon.get_height() // 2))
            screen.blit(font_med.render(name, True, WHITE), (rect.x + 70, rect.y + 8))
            info = val(lvl) if maxed else f"{val(lvl)}  >  {val(lvl + 1)}"
            screen.blit(font_small.render(info, True, GREY), (rect.x + 70, rect.y + 40))
            # цена и уровни
            if maxed:
                t = font_med.render("МАКС", True, GREEN)
                screen.blit(t, (rect.right - 14 - t.get_width(), rect.y + 8))
            else:
                afford = self.save["coins"] >= prices[lvl]
                t = font_med.render(str(prices[lvl]), True, YELLOW if afford else RED)
                screen.blit(t, (rect.right - 14 - t.get_width(), rect.y + 8))
                screen.blit(pygame.transform.scale(coin_frames[0], (20, 20)), (rect.right - 14 - t.get_width() - 24, rect.y + 11))
            for k in range(len(prices)):
                col = GOLD if k < lvl else (60, 70, 100)
                pygame.draw.rect(screen, col, (rect.right - 14 - (len(prices) - k) * 14, rect.y + 46, 11, 11), border_radius=2)
            self.buttons.append((rect, ("shop", i)))
            y += 80
        if self.msg_timer > 0:
            draw_text(screen, font_small, self.msg, self.msg_color, WIDTH // 2, 604)
        back = pygame.Rect(WIDTH // 2 - 80, 636, 160, 40)
        draw_button(screen, back, "НАЗАД", False, font_med)
        self.buttons.append((back, ("back",)))

    def draw_settings(self):
        self._demo_bg()
        self.buttons = []
        draw_panel(screen, pygame.Rect(14, 40, WIDTH - 28, 640), GOLD)
        draw_text(screen, font_big, "НАСТРОЙКИ", GOLD, WIDTH // 2, 52)
        # вкладки
        widths = [font_small.size(t)[0] for t in self.SET_TABS]
        pad = 14
        while sum(widths) + pad * 2 * len(widths) + 6 * (len(widths) - 1) > WIDTH - 52 and pad > 4:
            pad -= 1
        x = 26
        for i, label in enumerate(self.SET_TABS):
            rect = pygame.Rect(x, 104, widths[i] + pad * 2, 34)
            draw_button(screen, rect, label, i == self.set_tab, font_small, GOLD if i == self.set_tab else WHITE)
            self.buttons.append((rect, ("tab", i)))
            x += rect.width + 6
        top = 160
        if self.set_tab == 0:
            self._tab_general(top)
        elif self.set_tab == 1:
            y = top
            for para in HOW_TO_PLAY:
                for line in wrap_text(font_small, para, WIDTH - 80):
                    screen.blit(font_small.render(line, True, WHITE), (36, y))
                    y += 22
                y += 12
        elif self.set_tab == 2:
            y = top
            for keys, action in CONTROLS:
                screen.blit(font_small.render(keys, True, GOLD), (36, y))
                lines = wrap_text(font_small, action, 230)
                for line in lines:
                    screen.blit(font_small.render(line, True, WHITE), (216, y))
                    y += 22
                y += 14
        else:
            self._tab_ranks(top)
        back = pygame.Rect(WIDTH // 2 - 80, 626, 160, 40)
        draw_button(screen, back, "НАЗАД", False, font_med)
        self.buttons.append((back, ("back",)))

    def _tab_general(self, top):
        sv = self.save
        rows = [
            ("Музыка", sv["music_vol"]),
            ("Эффекты", sv["sfx_vol"]),
            ("Автопрыжок", self.auto_jump),
            ("Звук", not self.audio.muted),
        ]
        for i, (label, val) in enumerate(rows):
            y = top + i * 64
            row_rect = pygame.Rect(24, y - 8, WIDTH - 48, 52)
            if i == self.set_sel:
                pygame.draw.rect(screen, (46, 62, 104), row_rect, border_radius=10)
                pygame.draw.rect(screen, GOLD, row_rect, width=2, border_radius=10)
            screen.blit(font_med.render(label, True, WHITE), (38, y + 2))
            if i < 2:
                minus, plus = pygame.Rect(196, y, 34, 34), pygame.Rect(404, y, 34, 34)
                draw_button(screen, minus, "-", False, font_med)
                draw_button(screen, plus, "+", False, font_med)
                for k in range(10):
                    col = GOLD if k < val else (60, 70, 100)
                    pygame.draw.rect(screen, col, (240 + k * 16, y + 4, 12, 26), border_radius=3)
                self.buttons.append((minus, ("adj", i, -1)))
                self.buttons.append((plus, ("adj", i, 1)))
            else:
                btn = pygame.Rect(240, y, 198, 34)
                draw_button(screen, btn, "ВКЛ" if val else "ВЫКЛ", False, font_med, GREEN if val else GREY)
                self.buttons.append((btn, ("toggle", i)))
        draw_text(screen, font_tiny, "Стрелки вверх/вниз — выбор, влево/вправо — изменить", GREY, WIDTH // 2, 430)
        draw_text(screen, font_tiny, "Tab или Q/E — переключить вкладку", GREY, WIDTH // 2, 450)

    def _tab_ranks(self, top):
        best = self.save["best_score"]
        cur = rank_index(best, self.save["wins"] > 0)
        y = top
        for i, (need, name) in enumerate(RANKS):
            got = i <= cur
            col = GOLD if got else GREY
            screen.blit(font_med.render(name, True, col), (38, y))
            label = f"{need} очков" if i < len(RANKS) - 1 else f"{need} очков или победа"
            t = font_small.render(label, True, col)
            screen.blit(t, (WIDTH - 38 - t.get_width(), y + 4))
            y += 40
        y += 8
        for line in wrap_text(font_small, "Очки = метры + 5 за монету + 25 за кристалл + 30 за каждого сбитого врага (больше за комбо).", WIDTH - 80):
            screen.blit(font_small.render(line, True, WHITE), (36, y))
            y += 22
