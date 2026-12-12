# сохранение

import os
from .settings import SAVE_PATH


def load_save():
    data = {
        "best_meters": 0, "best_score": 0, "coins": 0, "wins": 0,
        "up_jumps": 0, "up_hearts": 0, "up_jetpack": 0, "up_magnet": 0, "up_star": 0, "up_shield": 0,
        "music_vol": 5, "sfx_vol": 8, "auto_jump": 0,
    }
    if os.path.exists(SAVE_PATH):
        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        if k in data:
                            data[k] = int(v)
        except (OSError, ValueError):
            pass
    return data


def write_save(data):
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            for k, v in data.items():
                f.write(f"{k}={v}\n")
    except OSError:
        pass
