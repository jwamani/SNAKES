from pygame import Vector2
from src.utils.settings import *
from src.core.snake import Snake





class BasicBehaviour:
    @staticmethod
    def calculate_direction(snake: Snake):
        if snake.is_dead:
            return Vector2(0,0)
        direction = BasicBehaviour.calculation_behaviour_vector(snake)

        return direction

    @staticmethod
    def calculation_behaviour_vector(snake: Snake):
        final_direction = Vector2(0,0)

        wall_avoidance = BasicBehaviour.calculate_wall_avoidance(snake)
        final_direction += wall_avoidance * 1.0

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