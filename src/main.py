import pygame
from .utils.settings import *
from .core.game_engine import GameManager


def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("SNAKE BATTLE ROYALE")
    clock = pygame.time.Clock()

    game_manager = GameManager()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        game_manager.update()

        screen.fill(BG_COLOR)
        game_manager.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()