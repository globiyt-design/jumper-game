# главный цикл

import pygame
from .game import Game
from .resources import clock
from .settings import FPS


def main():
    game = Game()
    while game.running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            game.handle_event(event)
        game.update(dt, pygame.key.get_pressed())
        game.draw()
    pygame.quit()
