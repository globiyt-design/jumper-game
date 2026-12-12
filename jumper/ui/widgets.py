# кнопки и панели

import pygame
from ..resources import font_big
from ..settings import DARK_PANEL, GOLD, WHITE


def draw_panel(surf, rect, border_col=WHITE):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, DARK_PANEL, (0, 0, rect.width, rect.height), border_radius=12)
    pygame.draw.rect(panel, border_col, (0, 0, rect.width, rect.height), width=2, border_radius=12)
    surf.blit(panel, rect.topleft)


def draw_text(surf, font, text, color, x, y, center=True):
    img = font.render(text, True, color)
    surf.blit(img, (x - img.get_width() // 2 if center else x, y))
    return img


def wrap_text(font, text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= width:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_icon(img, size):
    w, h = img.get_size()
    k = min(size / w, size / h)
    return pygame.transform.scale(img, (max(1, int(w * k)), max(1, int(h * k))))


def draw_button(surf, rect, label, selected, font=None, color=WHITE):
    font = font or font_big
    fill = (62, 86, 142) if selected else (34, 44, 74)
    border = GOLD if selected else (96, 118, 170)
    pygame.draw.rect(surf, fill, rect, border_radius=12)
    pygame.draw.rect(surf, border, rect, width=3 if selected else 2, border_radius=12)
    img = font.render(label, True, color)
    surf.blit(img, (rect.centerx - img.get_width() // 2, rect.centery - img.get_height() // 2))
