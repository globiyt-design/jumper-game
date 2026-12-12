# интерфейс в игре

import pygame
from ..helpers import rank_index
from ..resources import (
    clock,
    font_big,
    font_med,
    font_small,
    font_tiny,
    font_title,
    heart_small,
    jetpack_img,
    magnet_img,
    screen,
    shield_img,
    star_img,
)
from ..settings import (
    CYAN,
    GOAL_METERS,
    GOLD,
    GREEN,
    GREY,
    HEIGHT,
    RANKS,
    RED,
    WHITE,
    WIDTH,
    YELLOW,
)
from .widgets import draw_panel, draw_text


class HudMixin:
    def draw_hud(self):
        m = self.meters
        p = self.player
        draw_panel(screen, pygame.Rect(10, 10, WIDTH - 20, 66), (120, 180, 255))
        draw_text(screen, font_med, f"Высота: {m} / {GOAL_METERS} м", WHITE, 22, 14, False)
        c = font_med.render(f"Монеты: {self.run_total_coins}", True, YELLOW)
        screen.blit(c, (WIDTH - c.get_width() - 22, 14))
        draw_text(screen, font_small, f"Очки: {self.score}", GREEN, 22, 40, False)
        bar_x, bar_y, bar_w, bar_h = 22, 64, WIDTH - 44, 6
        pygame.draw.rect(screen, (40, 48, 72), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
        pygame.draw.rect(screen, GOLD, (bar_x, bar_y, int(bar_w * min(1.0, m / GOAL_METERS)), bar_h), border_radius=3)

        # сердца
        for i in range(p.hearts):
            screen.blit(heart_small, (22 + i * 25, 84))
        # бонусы справа
        y = 84
        for ok, img, txt, col in (
            (p.shield, shield_img, "ЩИТ", CYAN),
            (p.star_timer > 0, star_img, f"{p.star_timer:.1f}с", GOLD),
            (p.invuln > 0.05 and p.star_timer <= 0, shield_img, f"неуязвим {p.invuln:.1f}с", (190, 235, 255)),
            (p.jetpack_timer > 0, jetpack_img, f"{p.jetpack_timer:.1f}с", YELLOW),
            (p.magnet_timer > 0, magnet_img, f"{p.magnet_timer:.1f}с", (255, 130, 130)),
        ):
            if ok:
                small = pygame.transform.scale(img, (22, 22))
                t = font_small.render(txt, True, col)
                screen.blit(small, (WIDTH - 24 - t.get_width() - 28, y))
                screen.blit(t, (WIDTH - 20 - t.get_width(), y + 2))
                y += 26

        if self.zone_timer > 0:
            draw_panel(screen, pygame.Rect(WIDTH // 2 - 155, 236, 310, 38), GOLD)
            draw_text(screen, font_med, self.zone_text, GOLD, WIDTH // 2, 243)
        if self.rank_timer > 0:
            draw_panel(screen, pygame.Rect(WIDTH // 2 - 165, 284, 330, 44), GREEN)
            draw_text(screen, font_small, "НОВОЕ ЗВАНИЕ!", GREEN, WIDTH // 2, 288)
            draw_text(screen, font_med, self.rank_text, WHITE, WIDTH // 2, 304)

    def draw_pause(self):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((8, 10, 20, 150))
        screen.blit(shade, (0, 0))
        draw_panel(screen, pygame.Rect(60, 250, WIDTH - 120, 170), CYAN)
        draw_text(screen, font_title, "ПАУЗА", CYAN, WIDTH // 2, 266)
        draw_text(screen, font_med, "P / Esc — продолжить", WHITE, WIDTH // 2, 330)
        draw_text(screen, font_med, "Q — выйти в меню", WHITE, WIDTH // 2, 366)

    # отладочная надпись (задание 3)
    def draw_debug(self):
        p = self.player
        lines = [
            f"x={p.rect.x}  y={p.rect.y}",
            f"vx={p.vx:.0f}  vy={p.vy:.0f}",
            f"FPS: {clock.get_fps():.0f}",
            f"на земле: {int(p.grounded)}  возд.прыжков: {p.air_jumps}",
            f"платформ: {len(self.platforms)}  врагов: {len(self.hazards)}",
            f"метры: {self.meters}  очки: {self.score}",
        ]
        w = max(font_tiny.size(s)[0] for s in lines) + 14
        panel = pygame.Surface((w, 8 + 17 * len(lines)), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 150))
        screen.blit(panel, (8, 110))
        for i, s in enumerate(lines):
            screen.blit(font_tiny.render(s, True, (255, 255, 255)), (14, 114 + i * 17))

    def draw_results(self, win):
        score = self.score
        ri = rank_index(score, win)
        box = pygame.Rect(30, 90, WIDTH - 60, 560)
        draw_panel(screen, box, GOLD if win else RED)
        if win:
            draw_text(screen, font_title, "ТЫ ДОСТИГ СОЛНЦА!", GOLD, WIDTH // 2, 106)
            sub = f"Покорена высота: {GOAL_METERS} м"
        else:
            draw_text(screen, font_title, "ЗАБЕГ ОКОНЧЕН", RED, WIDTH // 2, 106)
            sub = self.death_reason
        draw_text(screen, font_med, sub, WHITE, WIDTH // 2, 158)
        draw_text(screen, font_med, f"Высота: {self.meters} м   Очки: {score}", WHITE, WIDTH // 2, 196)
        draw_text(screen, font_small, f"Монеты: {self.run_total_coins}   Кристаллы: {self.run_gems}   Сбито врагов: {self.stomps}", YELLOW, WIDTH // 2, 228)
        rec = f"Рекорд: {self.save['best_meters']} м / {self.save['best_score']} очков"
        draw_text(screen, font_small, rec + ("   НОВЫЙ!" if self.new_record else ""), CYAN, WIDTH // 2, 252)

        draw_panel(screen, pygame.Rect(50, 286, WIDTH - 100, 74), GOLD)
        draw_text(screen, font_small, "ТВОЁ ЗВАНИЕ", GREY, WIDTH // 2, 292)
        draw_text(screen, font_big, RANKS[ri][1], GOLD, WIDTH // 2, 312)
        if ri < len(RANKS) - 1:
            need = RANKS[ri + 1][0]
            prev = RANKS[ri][0]
            frac = (score - prev) / max(1, need - prev)
            pygame.draw.rect(screen, (40, 48, 72), (60, 372, WIDTH - 120, 10), border_radius=5)
            pygame.draw.rect(screen, GREEN, (60, 372, int((WIDTH - 120) * max(0, min(1, frac))), 10), border_radius=5)
            draw_text(screen, font_tiny, f"До звания «{RANKS[ri + 1][1]}»: {max(0, need - score)} очков", WHITE, WIDTH // 2, 388)
        else:
            draw_text(screen, font_tiny, "Высшее звание получено!", GREEN, WIDTH // 2, 380)

        draw_text(screen, font_small, "ЦЕЛИ ЗАБЕГА", GREY, WIDTH // 2, 420)
        yy = 446
        for text, done in self.goals():
            col = GREEN if done else GREY
            pygame.draw.circle(screen, col, (62, yy + 9), 7, 0 if done else 2)
            draw_text(screen, font_small, text, col, 80, yy, False)
            yy += 28
        draw_text(screen, font_med, "ПРОБЕЛ — играть снова   Esc — меню", WHITE, WIDTH // 2, 610)
