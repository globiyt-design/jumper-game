# настройки

import os


WIDTH, HEIGHT = 480, 720
FPS = 60
GOAL_METERS = 10000
PIXELS_PER_METER = 10

# отладка: F3 надпись, F4 print
DEBUG_OVERLAY_DEFAULT = False
DEBUG_PRINT_DEFAULT = False

# физика
GRAVITY = 1280.0
MAX_FALL = 950.0
JUMP_V = -720.0
DOUBLE_JUMP_V = -640.0
MOVE_SPEED = 360.0
JETPACK_TIME = 3.0  # сколько длится ракета
JETPACK_AFTER_INVULN = 3.0  # неуязвимость после ракеты
STAR_TIME = 6.0  # звезда
START_HEARTS = 3
MAX_HEARTS = 6
COYOTE_TIME = 0.10
JUMP_BUFFER = 0.12

# цвета
WHITE = (255, 255, 255)
BLACK = (18, 20, 28)
YELLOW = (255, 220, 65)
RED = (235, 70, 70)
CYAN = (100, 225, 255)
GOLD = (255, 195, 45)
GREEN = (110, 230, 130)
GREY = (150, 160, 185)
DARK_PANEL = (18, 22, 34, 205)

# локации: метр, название, музыка
ZONES = [
    (0, "1. ЗЕЛЁНЫЕ ЛУГА", "zone_1"),
    (1000, "2. ТЁМНЫЙ ЛЕС", "zone_forest"),
    (2000, "3. ВЫСОКИЕ ГОРЫ", "zone_2"),
    (3200, "4. ЛЕДЯНЫЕ ПИКИ", "zone_ice"),
    (4400, "5. ОБЛАЧНОЕ НЕБО", "zone_3"),
    (5600, "6. ОТКРЫТЫЙ КОСМОС", "zone_4"),
    (7000, "7. АСТЕРОИДНОЕ ПОЛЕ", "zone_rock"),
    (8400, "8. ОРБИТА СОЛНЦА", "zone_5"),
]

# звания: очки и название
RANKS = [
    (0, "Новичок"),
    (500, "Прыгун"),
    (1500, "Лесной бегун"),
    (3000, "Скалолаз"),
    (4800, "Покоритель льдов"),
    (6500, "Облачный странник"),
    (8500, "Космонавт"),
    (11000, "Звёздный капитан"),
    (14000, "Покоритель Солнца"),
]

HAZARD_NAMES = {
    "bat": "Тебя сбила летучая мышь",
    "spike": "Ты наткнулся на шипы",
    "saw": "Тебя разрезала пила",
    "ghost": "Тебя настиг призрак",
    "bee": "Тебя ужалила пчела",
    "slime": "Тебя поймал слизень",
    "spider": "Тебя поймал паук",
    "icicle": "На тебя упала сосулька",
    "mine": "Ты подорвался на мине",
    "asteroid": "Тебя расплющил астероид",
    "rock": "Тебя придавил камень",
    "fireball": "Тебя сжёг огненный шар",
    "ufo": "Тебя сжёг луч НЛО",
    "meteor": "В тебя попал метеорит",
    "fall": "Ты упал в бездну",
}

# пути
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")
SND_DIR = os.path.join(BASE_DIR, "assets", "sounds")
SAVE_PATH = os.path.join(BASE_DIR, "save.txt")

# размеры платформы
PLAT_W, PLAT_H = 110, 22
