# окно, шрифты, картинки

import os
import pygame
from .settings import HEIGHT, IMG_DIR, PLAT_H, SND_DIR, WIDTH


pygame.init()
AUDIO_OK = True
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2)
    pygame.mixer.set_num_channels(16)
    pygame.mixer.set_reserved(2)  # первые 2 канала для музыки
except pygame.error:
    AUDIO_OK = False

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jumper")
clock = pygame.time.Clock()


def load_image(name, size=None):
    img = pygame.image.load(os.path.join(IMG_DIR, name)).convert_alpha()
    if size:
        img = pygame.transform.scale(img, size)
    return img


def load_sheet(name, frames, size):
    sheet = load_image(name)
    fw, fh = sheet.get_width() // frames, sheet.get_height()
    return [pygame.transform.scale(sheet.subsurface((i * fw, 0, fw, fh)), size) for i in range(frames)]


def load_sound(name):
    path = os.path.join(SND_DIR, name)
    if AUDIO_OK and os.path.exists(path):
        try:
            return pygame.mixer.Sound(path)
        except pygame.error:
            return None
    return None


font_title = pygame.font.SysFont("arial", 38, bold=True)
font_big = pygame.font.SysFont("arial", 28, bold=True)
font_med = pygame.font.SysFont("arial", 21, bold=True)
font_small = pygame.font.SysFont("arial", 16, bold=True)
font_tiny = pygame.font.SysFont("consolas,couriernew,monospace", 14, bold=True)

SPRITE_SIZE = (46, 52)
idle_sheet = load_image("idle.png")
_iw, _ih = idle_sheet.get_width() // 2, idle_sheet.get_height()
img_idle = pygame.transform.scale(idle_sheet.subsurface((0, 0, _iw, _ih)), SPRITE_SIZE)
img_jump = load_image("jump.png", SPRITE_SIZE)
img_fall = load_image("fall.png", SPRITE_SIZE)
img_hurt = load_image("hit.png", SPRITE_SIZE)
img_run = load_sheet("run.png", 4, SPRITE_SIZE)

_plat_src = {n: load_image(f"plat_{n}.png") for n in ("normal", "space", "moving", "crumble", "spring", "boost", "ice", "cloud", "mushroom")}
_plat_cache = {}


def plat_sprite(ptype, is_space, width):
    key = ("space" if (ptype == "normal" and is_space) else ptype, width)
    if key not in _plat_cache:
        _plat_cache[key] = pygame.transform.scale(_plat_src[key[0]], (width, PLAT_H))
    return _plat_cache[key]


coin_frames = load_sheet("coin.png", 4, (26, 26))
gem_frames = load_sheet("gem.png", 4, (28, 28))
bat_frames = load_sheet("enemy.png", 2, (46, 30))
slime_frames = load_sheet("slime.png", 2, (44, 28))
spider_frames = load_sheet("spider.png", 2, (44, 36))
bee_frames = load_sheet("bee.png", 2, (44, 34))
ufo_frames = load_sheet("ufo.png", 2, (66, 30))
ghost_frames = load_sheet("ghost.png", 2, (40, 46))
spike_img = load_image("trap.png", (44, 22))
shield_img = load_image("shield.png", (30, 30))
jetpack_img = load_image("rocket.png", (34, 42))
_mg = load_image("magnet.png")
magnet_img = pygame.transform.scale(_mg, (_mg.get_width() * 3, _mg.get_height() * 3))
star_img = load_image("star.png", (30, 30))
heart_img = load_image("heart.png", (30, 26))
heart_small = load_image("heart.png", (22, 19))
icicle_img = load_image("icicle.png", (18, 44))
mine_img = load_image("mine.png", (42, 42))
_ast = load_image("asteroid.png", (58, 58))
asteroid_frames = [pygame.transform.rotate(_ast, i * 30) for i in range(12)]
rock_img = load_image("asteroid.png", (30, 30))
saw_base = load_image("saw.png", (36, 36))
saw_frames = [pygame.transform.rotate(saw_base, i * 30) for i in range(12)]
meteor_img = load_image("meteor.png", (28, 52))

planet_sprites = {
    "moon": load_image("planet_moon.png", (85, 85)),
    "mars": load_image("planet_mars.png", (76, 76)),
    "saturn": load_image("planet_saturn.png", (135, 86)),
    "neptune": load_image("planet_neptune.png", (96, 96)),
}
sun_goal_img = load_image("sun_goal.png", (280, 280))
