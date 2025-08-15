import random
import time
from typing import List, Tuple, Optional
from utils.math_utils import Vector2, vector2_to_int_tuple
from utils.constants import *
from utils.logger import game_logger


class Food:
    """Food item that snakes can eat"""

    def __init__(self, x: float, y: float, food_type: int = NORMAL_FOOD):
        self.position = Vector2(x, y)
        self.type = food_type
        self.size = FOOD_SIZE
        self.spawn_time = time.time()

        # Visual properties
        self.pulse_offset = random.random() * 6.28  # Random phase for pulsing

    def get_color(self) -> Tuple[int, int, int]:
        """Get food color based on type"""
        return FOOD_TYPE_COLORS.get(self.type, WHITE)

    def get_visual_size(self) -> float:
        """Get visual size with pulsing effect for special foods"""
        base_size = self.size

        if self.type != NORMAL_FOOD:
            # Pulsing effect for special foods
            pulse = 1.0 + 0.3 * abs(time.time() * 2 + self.pulse_offset) % 1.0
            return base_size * pulse

        return base_size

    def is_expired(self, max_age: float = 30.0) -> bool:
        """Check if food has expired"""
        return time.time() - self.spawn_time > max_age


class FoodManager:
    """Manages food spawning and lifecycle"""

    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.foods: List[Food] = []
        self.last_spawn_time = time.time()
        self.spawn_margin = 5  # Don't spawn too close to edges

    def update(self, dt: float):
        """Update food system"""
        # Remove expired food
        self._remove_expired_food()

        # Spawn new food if needed
        if self._should_spawn_food():
            self._spawn_food()

    def _should_spawn_food(self) -> bool:
        """Check if we should spawn new food"""
        current_time = time.time()
        time_since_spawn = current_time - self.last_spawn_time

        return (
            len(self.foods) < MAX_FOOD_ON_SCREEN and time_since_spawn >= FOOD_SPAWN_RATE
        )

    def _spawn_food(self):
        """Spawn a new food item"""
        # Random position with margin from edges
        x = random.uniform(self.spawn_margin, self.screen_width - self.spawn_margin)
        y = random.uniform(self.spawn_margin, self.screen_height - self.spawn_margin)

        # Determine food type
        food_type = self._get_random_food_type()

        # Create food
        food = Food(x, y, food_type)
        self.foods.append(food)
        self.last_spawn_time = time.time()

        # Log food spawn
        food_type_name = self._get_food_type_name(food_type)
        game_logger.log_game_event(
            "FOOD_SPAWN", details=f"type={food_type_name} position=({x:.1f},{y:.1f})"
        )

    def _get_random_food_type(self) -> int:
        """Get random food type based on spawn chances"""
        if random.random() < SPECIAL_FOOD_CHANCE:
            # Special food types (equal chance for each)
            return random.choice(
                [SPEED_BOOST_FOOD, SLOW_FOOD, IMMUNITY_FOOD, GROWTH_FOOD, SHRINK_FOOD]
            )
        else:
            return NORMAL_FOOD

    def _get_food_type_name(self, food_type: int) -> str:
        """Get food type name for logging"""
        names = {
            NORMAL_FOOD: "normal",
            SPEED_BOOST_FOOD: "speed_boost",
            SLOW_FOOD: "slow",
            IMMUNITY_FOOD: "immunity",
            GROWTH_FOOD: "growth",
            SHRINK_FOOD: "shrink",
        }
        return names.get(food_type, "unknown")

    def _remove_expired_food(self):
        """Remove old food items"""
        current_time = time.time()
        self.foods = [food for food in self.foods if not food.is_expired()]

    def remove_food(self, food: Food):
        """Remove specific food item"""
        if food in self.foods:
            self.foods.remove(food)

    def check_food_collision(self, position: Vector2, radius: float) -> Optional[Food]:
        """Check if position collides with any food"""
        for food in self.foods:
            distance = position.distance_to(food.position)
            if distance <= radius + food.size:
                return food
        return None

    def get_nearest_food(self, position: Vector2) -> Tuple[Optional[Food], float]:
        """Get nearest food to position and distance"""
        if not self.foods:
            return None, float("inf")

        nearest_food: Optional[Food] = None
        min_distance = float("inf")

        for food in self.foods:
            distance = position.distance_to(food.position)
            if distance < min_distance:
                min_distance = distance
                nearest_food = food

        return nearest_food, min_distance

    def get_food_in_radius(self, position: Vector2, radius: float) -> List[Food]:
        """Get all food items within radius"""
        nearby_food = []
        for food in self.foods:
            distance = position.distance_to(food.position)
            if distance <= radius:
                nearby_food.append(food)
        return nearby_food

    def force_spawn_food(self, x: float, y: float, food_type: int = NORMAL_FOOD):
        """Force spawn food at specific location (for testing)"""
        food = Food(x, y, food_type)
        self.foods.append(food)
        return food

    def clear_all_food(self):
        """Remove all food items"""
        self.foods.clear()

    def get_food_count(self) -> int:
        """Get total food count"""
        return len(self.foods)

    def get_food_by_type(self, food_type: int) -> List[Food]:
        """Get all food of specific type"""
        return [food for food in self.foods if food.type == food_type]
