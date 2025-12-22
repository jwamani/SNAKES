from functools import lru_cache

from pygame import Vector2
import random

from src.core.food import Food
from src.utils.settings import *
from src.core.snake import Snake




class BasicBehaviour:
    @staticmethod
    def calculate_direction(snake: Snake, food_items: list[Food]):
        if snake.is_dead:
            return Vector2(0,0)
        nearest_food = BasicBehaviour.find_nearest_food(snake, food_items)

        direction = BasicBehaviour.calculation_behaviour_vector(snake, nearest_food)

        return direction

    @staticmethod
    def calculate_random_movement(snake: Snake) :
        """Calculate random movement direction with smooth turning behavior"""
        # Use snake's current velocity as a basis for momentum
        if snake.velocity.length_squared() > 0 :
            # Add some randomness to current direction for smooth turning
            current_dir = snake.velocity.normalize()

            # Larger random offset for more visible turning (increased from 0.3 to 0.8)
            random_offset = Vector2(
                    random.uniform( -0.8, 0.8 ), random.uniform( -0.8, 0.8 )
            )
            return current_dir + random_offset
        else :
            # Completely random direction to get started
            return Vector2( random.uniform( -1, 1 ), random.uniform( -1, 1 ) )

    @staticmethod
    def calculation_behaviour_vector(snake: Snake, nearest_food):
        final_direction = Vector2(0,0)

        # Add food seeking behavior (uncommented for proper snake behavior)
        if nearest_food:
            food_seeking = BasicBehaviour.calculate_food_seeking(snake, nearest_food)
            final_direction += food_seeking * 2.1 # 1.5 weight for strong food attraction

        # Add wall avoidance (keeps snakes away from edges)
        wall_avoidance = BasicBehaviour.calculate_wall_avoidance(snake)
        final_direction += wall_avoidance * 1.5

        # Add random wandering only if no strong direction exists
        # This creates natural exploration behavior when not chasing food
        if final_direction.length_squared() < 0.1:
            random_wander = BasicBehaviour.calculate_random_movement(snake)
            final_direction += random_wander * 0.8  # Weak wandering when no goal

        # Normalize to get consistent direction (magnitude 1.0)
        if final_direction.length_squared() > 0:
            final_direction.normalize_ip()

        return final_direction

    @staticmethod
    def calculate_wall_avoidance(snake) :
        avoidance = Vector2( 0, 0 )
        pos = snake.head_position

        # Check distance to each wall
        dist_to_left = pos.x
        dist_to_right = SCREEN_WIDTH - pos.x
        dist_to_top = pos.y
        dist_to_bottom = SCREEN_HEIGHT - pos.y

        # Apply avoidance force if too close to walls
        if dist_to_left < WALL_AVOIDANCE_DISTANCE :
            avoidance.x += (WALL_AVOIDANCE_DISTANCE - dist_to_left) / WALL_AVOIDANCE_DISTANCE

        if dist_to_right < WALL_AVOIDANCE_DISTANCE :
            avoidance.x -= (WALL_AVOIDANCE_DISTANCE - dist_to_right) / WALL_AVOIDANCE_DISTANCE

        if dist_to_top < WALL_AVOIDANCE_DISTANCE :
            avoidance.y += ( WALL_AVOIDANCE_DISTANCE - dist_to_top) / WALL_AVOIDANCE_DISTANCE

        if dist_to_bottom < WALL_AVOIDANCE_DISTANCE :
            avoidance.y -= (WALL_AVOIDANCE_DISTANCE - dist_to_bottom) / WALL_AVOIDANCE_DISTANCE

        return avoidance * PROACTIVE_AVOIDANCE_STRENGTH

    @staticmethod
    def find_nearest_food(snake: Snake, food_items: list[Food]):
        if not food_items:
            return None

        return min(
                food_items,
                key=lambda food: BasicBehaviour._cached_distance(
                        snake.head_position.x,
                        snake.head_position.y,
                        food.position.x,
                        food.position.y
                ),
                default=None
        )

    @staticmethod
    def calculate_food_seeking(snake, food) :
        """Calculate direction to seek food"""
        if not food :
            return Vector2( 0, 0 )

        # Vector from snake to food
        food_direction = food.position - snake.head_position

        if food_direction.length_squared() > 0 :
            food_direction.normalize_ip()

        return food_direction

    @staticmethod
    @lru_cache(maxsize=1024)
    def _cached_distance(x1,y1,x2,y2):
        dx = x2 - x1
        dy = y2 - y1
        return (dx * dx + dy * dy) ** 0.5