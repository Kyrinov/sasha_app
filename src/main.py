import pygame
import sys
from game import Game
from constants import SCREEN_W, SCREEN_H, FPS, TITLE

def main():
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    game = Game(screen, clock)
    game.run()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()