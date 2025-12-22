import random
import time

import pygame
from pygame import Vector2

from src.utils.settings import FOOD_RADIUS, SCREEN_WIDTH, FOOD_COLOR


class Food:
    def __init__(self, food_type="normal"):
        self.position = Vector2(
            random.randint(FOOD_RADIUS, SCREEN_WIDTH - FOOD_RADIUS),
            random.randint(FOOD_RADIUS, SCREEN_WIDTH - FOOD_RADIUS)
        )

        self.radius = FOOD_RADIUS
        self.food_type = food_type
        self.creation_time = time.time()

        self._setup_food_properties()

    def _setup_food_properties(self):
        if self.food_type == "normal":
            self.color = FOOD_COLOR

    def draw(self, screen):
        age = time.time() - self.creation_time

        pygame.draw.circle(
                screen,
                self.color,
                (int(self.position.x), int(self.position.y)),
                self.radius
        )
def create_food(food_type=None):
    return Food("normal" if food_type is None else food_type)