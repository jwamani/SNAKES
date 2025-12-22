import random
import time

from pygame import Vector2

from src.core.basic_behaviour import BasicBehaviour
from src.core.snake import Snake
from src.utils.settings import SCREEN_WIDTH, SCREEN_HEIGHT, NORMAL_SNAKE_BODY_COLOR, MAX_SNAKES_ON_SCREEN, \
    SNAKE_SPAWN_INTERVAL_MIN, SNAKE_SPAWN_INTERVAL_MAX


class GameManager:
    def __init__(self):
        self.snakes: list[Snake] = []
        self.score = 0
        self.game_over = False
        self.winner = None
        self.last_snake_spawn_time = time.time()

    def update(self):
        for snake in self.snakes[:]:
            if snake.is_dead:
                continue
            # todo: implement behaviour
            direction = BasicBehaviour.calculate_direction(snake)
            dt = 1/60
            snake.move(direction, dt=dt)

        if len(self.snakes) < MAX_SNAKES_ON_SCREEN  and time.time() - self.last_snake_spawn_time > random.uniform(SNAKE_SPAWN_INTERVAL_MIN, SNAKE_SPAWN_INTERVAL_MAX):
            self.spawn_snake()
            self.last_snake_spawn_time = time.time()

        # for snake in self.snakes:
        #     snake.grow()




    def cleanup_dead_snakes(self):
        """remove dead snakes that have been dead for a while"""
        current_time = time.time()
        self.snakes = [
                snake for snake in self.snakes if not snake.is_dead or (current_time - getattr(snake, "death_time", current_time)) < 3.0
        ]

    def spawn_snake(self):
        """spawn a new snake at a random position with random color"""
        x = random.randint(100, SCREEN_WIDTH - 100)
        y = random.randint(100, SCREEN_HEIGHT - 100)
        color_variation = (
            random.randint(-20, 20),
            random.randint(-20, 20),
            random.randint(-20, 20),
        )
        if random.random() < 0.8: # 80% chance normal color
            base_color = NORMAL_SNAKE_BODY_COLOR
        else:
            base_color = (
                random.randint(50,200),
                random.randint(50,200),
                random.randint(50,200),
            )
        color = (
            max(0, min(255, base_color[0] + color_variation[0])),
            max(0, min(255, base_color[1] + color_variation[1])),
            max(0, min(255, base_color[2] + color_variation[2])),
        )
        new_snake = Snake(x, y, color)

        # random initial direction
        direction = Vector2(random.uniform(-1,1), random.uniform(-1,1))
        if direction.length_squared() > 0:
            direction.normalize_ip()
            new_snake.move(direction)
        self.snakes.append(new_snake)

    def draw(self, screen):
        for snake in self.snakes:
            snake.draw(screen)