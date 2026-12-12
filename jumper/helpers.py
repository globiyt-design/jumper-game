# мелкие функции

from .settings import RANKS, ZONES


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return (int(lerp(c1[0], c2[0], t)), int(lerp(c1[1], c2[1], t)), int(lerp(c1[2], c2[2], t)))


def zone_index(meters):
    idx = 0
    for i, z in enumerate(ZONES):
        if meters >= z[0]:
            idx = i
    return idx


def rank_index(score, won=False):
    if won:
        return len(RANKS) - 1
    idx = 0
    for i, (need, _name) in enumerate(RANKS):
        if score >= need:
            idx = i
    return idx


def clamp01(v):
    return max(0.0, min(1.0, v))
