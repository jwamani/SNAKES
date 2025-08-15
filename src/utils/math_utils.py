import math
import pygame
from typing import Tuple, Union

# Use Pygame's optimized Vector2 class
Vector2 = pygame.math.Vector2


# Utility functions for Vector2 operations
def vector2_to_int_tuple(vec: Vector2) -> Tuple[int, int]:
    """Convert Vector2 to integer tuple for drawing"""
    return (int(vec.x), int(vec.y))


def vector2_from_tuple(tup: Tuple[float, float]) -> Vector2:
    """Create Vector2 from tuple"""
    return Vector2(tup[0], tup[1])


def vector2_clamp_magnitude(vec: Vector2, max_magnitude: float) -> Vector2:
    """Clamp vector magnitude to maximum value"""
    if vec.length() > max_magnitude:
        return vec.normalize() * max_magnitude
    return vec


def vector2_wrap_position(
    pos: Vector2, screen_width: int, screen_height: int
) -> Vector2:
    """Wrap position around screen boundaries"""
    x = pos.x % screen_width
    y = pos.y % screen_height
    return Vector2(x, y)


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value between min and max"""
    return max(min_val, min(value, max_val))


def lerp(start: float, end: float, factor: float) -> float:
    """Linear interpolation between start and end"""
    return start + (end - start) * factor


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Calculate distance between two points"""
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def distance_squared(x1: float, y1: float, x2: float, y2: float) -> float:
    """Calculate squared distance between two points (faster)"""
    return (x2 - x1) ** 2 + (y2 - y1) ** 2


def normalize_angle(angle: float) -> float:
    """Normalize angle to [-π, π] range"""
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle


def interpolate_color(
    color1: Tuple[int, int, int], color2: Tuple[int, int, int], factor: float
) -> Tuple[int, int, int]:
    """Interpolate between two RGB colors"""
    factor = clamp(factor, 0.0, 1.0)
    r = int(color1[0] + (color2[0] - color1[0]) * factor)
    g = int(color1[1] + (color2[1] - color1[1]) * factor)
    b = int(color1[2] + (color2[2] - color1[2]) * factor)
    return (r, g, b)


def circle_collision(
    pos1: Vector2, radius1: float, pos2: Vector2, radius2: float
) -> bool:
    """Check collision between two circles"""
    distance_sq = pos1.distance_squared_to(pos2)
    radius_sum = radius1 + radius2
    return distance_sq <= radius_sum * radius_sum
