import time
import uuid
from typing import List, Optional, Tuple
from utils.math_utils import Vector2, vector2_to_int_tuple
from utils.constants import *
from utils.logger import game_logger
from core.physics import PhysicsBody


class SnakeSegment:
    """Individual segment of a snake"""

    def __init__(self, position: Vector2, size: float = SNAKE_SEGMENT_SIZE):
        self.position = position.copy()
        self.size = size
        self.target_position = position.copy()

    def update_follow(self, target: Vector2, speed: float = 0.3):
        """Update segment to follow target position"""
        # Smooth following using lerp
        self.position = self.position.lerp(target, speed)


class Snake:
    """Snake entity with physics-based movement"""

    def __init__(self, x: float, y: float, snake_id: Optional[str] = None):
        self.id = snake_id or str(uuid.uuid4())[:8]

        # Physics body for the head
        self.physics_body = PhysicsBody(x, y, SNAKE_SEGMENT_SIZE)
        self.physics_body.max_speed = SNAKE_BASE_SPEED
        self.physics_body.friction = SNAKE_FRICTION

        # Snake properties
        self.segments: List[SnakeSegment] = []
        self.direction = Vector2(1, 0)  # Initial direction (right)
        self.is_hunter = False
        self.size = SNAKE_INITIAL_SIZE
        self.food_eaten = 0

        # Path tracking for realistic segment following (optimized like reference)
        self.head_path: List[Vector2] = []  # Store head positions for segment following
        self.max_path_length = 50  # Reasonable path history to keep
        self.path_update_frequency = 2  # Update path every N frames for performance
        self.path_update_counter = 0

        # Starvation system
        self.last_food_time = time.time()
        self.is_starving = False
        self.starvation_warning = False

        # Visual effects
        self.effect_type = None
        self.effect_end_time = 0
        self.pulsing_color = None

        # Initialize segments
        self._create_initial_segments()

        # Log spawn
        game_logger.log_snake_spawn(self.id, (x, y), "normal")

    def _create_initial_segments(self):
        """Create initial snake segments with proper spacing exactly like reference implementation"""
        self.segments = []
        for i in range(self.size):
            # Reference implementation: segments initially overlap by half their radius for connected look
            offset_x = i * SNAKE_SEGMENT_SIZE * 1.0  # Exact reference spacing
            segment_pos = Vector2(
                self.physics_body.position.x - offset_x, self.physics_body.position.y
            )
            self.segments.append(SnakeSegment(segment_pos))

    @property
    def head_position(self) -> Vector2:
        """Get head position"""
        return self.physics_body.position

    @property
    def head_segment(self) -> Optional[SnakeSegment]:
        """Get head segment"""
        return self.segments[0] if self.segments else None

    def set_direction(self, direction: Vector2):
        """Set movement direction"""
        if direction.length() > 0:
            self.direction = direction.normalize()

    def move_toward(self, target: Vector2, speed_multiplier: float = 1.0):
        """Move snake toward target position"""
        if target:
            direction_to_target = (target - self.head_position).normalize()
            self.set_direction(direction_to_target)

            # Apply movement force
            force = self.direction * SNAKE_ACCELERATION * speed_multiplier
            self.physics_body.apply_force(force)

    def update(self, dt: float):
        """Update snake state"""
        # Update physics
        self.physics_body.update_physics(dt)

        # Update speed based on size (smaller snakes are faster)
        self._update_speed_by_size()

        # Track head position for realistic segment following
        self._track_head_path()

        # Update segments to follow the head's path
        self._update_segments()

        # Check starvation
        self._update_starvation()

        # Update effects
        self._update_effects()

        # Check hunter transformation
        self._check_hunter_transformation()

    def _update_speed_by_size(self):
        """Adjust snake speed based on size exactly like reference implementation"""
        # Reference implementation: inverse relationship - larger snake, slower and less agile
        # max_speed = BASE_MAX_SPEED / (1 + (size - initial_length) * SIZE_SPEED_PENALTY_FACTOR)
        size_penalty_factor = 0.05  # Reference value
        initial_length = SNAKE_INITIAL_SIZE

        base_speed = SNAKE_BASE_SPEED / (
            1 + (self.size - initial_length) * size_penalty_factor
        )

        # Ensure minimum speed like reference
        base_speed = max(50, base_speed)  # Reference minimum speed

        # Apply hunter modifier if applicable (reference implementation)
        if self.is_hunter:
            base_speed *= 0.9  # Reference hunter speed penalty

        self.physics_body.max_speed = base_speed

    def _track_head_path(self):
        """Track head position for realistic segment following - reference implementation style"""
        current_head_pos = self.physics_body.position.copy()

        # Reference implementation: Add current position to path every update
        self.head_path.append(current_head_pos)

        # Limit path length to prevent memory issues (reference keeps reasonable history)
        if len(self.head_path) > self.max_path_length:
            self.head_path.pop(0)

    def _update_segments(self):
        """Update all segments to follow the head's exact path - reference implementation style"""
        if not self.segments or len(self.head_path) < 2:
            return

        # Head segment always follows physics body exactly
        if len(self.segments) > 0:
            self.segments[0].position = self.physics_body.position.copy()

        # Each body segment follows the path the head took (reference implementation)
        for i in range(1, len(self.segments)):
            # Calculate distance back in path - reference uses segment spacing
            distance_back = i * SNAKE_SEGMENT_SIZE * 1.0  # Exact reference calculation

            # Find the target position in the head's path
            target_pos = self._get_path_position(distance_back)

            if target_pos:
                # Reference implementation uses very high responsiveness for smooth connected movement
                follow_speed = 0.98  # Maximum responsiveness like reference
                self.segments[i].position = self.segments[i].position.lerp(
                    target_pos, follow_speed
                )

    def _get_path_position(self, distance_back: float) -> Optional[Vector2]:
        """Get position from head path at specified distance back"""
        if len(self.head_path) < 2:
            return None

        # Start from the most recent position and work backwards
        current_distance = 0.0

        for i in range(len(self.head_path) - 1, 0, -1):
            current_pos = self.head_path[i]
            prev_pos = self.head_path[i - 1]

            # Calculate distance between these two path points
            segment_distance = current_pos.distance_to(prev_pos)

            # Check if our target distance falls within this segment
            if current_distance + segment_distance >= distance_back:
                # Interpolate between the two points
                remaining_distance = distance_back - current_distance
                t = remaining_distance / segment_distance if segment_distance > 0 else 0

                # Return interpolated position
                return prev_pos.lerp(current_pos, 1 - t)

            current_distance += segment_distance

        # If we've gone through the entire path, return the oldest position
        return self.head_path[0] if self.head_path else None

    def _update_starvation(self):
        """Update starvation state"""
        current_time = time.time()
        time_since_food = current_time - self.last_food_time

        # Check starvation warning
        if time_since_food >= STARVATION_WARNING_TIME and not self.starvation_warning:
            self.starvation_warning = True
            game_logger.log_starvation_warning(self.id, time_since_food)

        # Check starvation death
        if time_since_food >= STARVATION_DEATH_TIME:
            self.is_starving = True

    def _update_effects(self):
        """Update active effects"""
        current_time = time.time()

        if self.effect_type and current_time >= self.effect_end_time:
            self._clear_effect()

    def _check_hunter_transformation(self):
        """Check if snake should transform into hunter"""
        if not self.is_hunter and self.food_eaten >= HUNTER_EVOLUTION_FOOD_COUNT:
            self._transform_to_hunter()

    def _transform_to_hunter(self):
        """Transform snake into hunter"""
        self.is_hunter = True
        self.physics_body.max_speed *= 0.9  # Slightly slower but more powerful

        game_logger.log_hunter_transform(
            self.id, vector2_to_int_tuple(self.head_position), self.size
        )

    def eat_food(self, food_type: int = NORMAL_FOOD):
        """Snake eats food and grows"""
        self.last_food_time = time.time()
        self.starvation_warning = False
        self.food_eaten += 1

        # Apply food effects
        if food_type == NORMAL_FOOD:
            self._grow(1)
        elif food_type == SPEED_BOOST_FOOD:
            self._apply_speed_boost()
            self._grow(1)
        elif food_type == SLOW_FOOD:
            self._apply_slow_effect()
            self._grow(1)
        elif food_type == IMMUNITY_FOOD:
            self._apply_immunity()
            self._grow(1)
        elif food_type == GROWTH_FOOD:
            self._grow(GROWTH_FOOD_SIZE_INCREASE)
        elif food_type == SHRINK_FOOD:
            self._shrink(SHRINK_FOOD_SIZE_DECREASE)

        game_logger.log_food_eaten(self.id, str(food_type), self.size)

    def _grow(self, amount: int):
        """Grow snake by amount with proper segment placement"""
        for _ in range(amount):
            if self.segments:
                # Add new segment at tail position like reference implementation
                tail_segment = self.segments[-1]
                new_segment = SnakeSegment(tail_segment.position.copy())
                self.segments.append(new_segment)
                self.size += 1

        # Update speed since size changed (recalculate based on new size)
        self._update_speed_by_size()

    def _shrink(self, amount: int):
        """Shrink snake by amount"""
        for _ in range(amount):
            if len(self.segments) > SHRINK_FOOD_MIN_SIZE:
                self.segments.pop()
                self.size -= 1

        # Update speed since size changed
        self._update_speed_by_size()

    def _apply_speed_boost(self):
        """Apply speed boost effect"""
        self.effect_type = "speed_boost"
        self.effect_end_time = time.time() + SPEED_BOOST_DURATION
        self.physics_body.max_speed = SNAKE_BASE_SPEED * SPEED_BOOST_MULTIPLIER

    def _apply_slow_effect(self):
        """Apply slow effect"""
        self.effect_type = "slow"
        self.effect_end_time = time.time() + SLOW_EFFECT_DURATION
        self.physics_body.max_speed = SNAKE_BASE_SPEED * SLOW_EFFECT_MULTIPLIER

    def _apply_immunity(self):
        """Apply immunity effect"""
        self.effect_type = "immunity"
        self.effect_end_time = time.time() + IMMUNITY_DURATION

    def _clear_effect(self):
        """Clear active effect"""
        self.effect_type = None
        self.effect_end_time = 0
        self.physics_body.max_speed = SNAKE_BASE_SPEED

        # Adjust speed for hunter
        if self.is_hunter:
            self.physics_body.max_speed *= 0.9

    def can_eat_snake(self, other_snake: "Snake") -> bool:
        """Check if this snake can eat another snake"""
        # Only hunters can eat other snakes
        if not self.is_hunter:
            return False

        # Cannot eat snakes with immunity effect
        if other_snake.effect_type == "immunity":
            return False

        # Hunter vs Normal Snake: Can always eat (regardless of size)
        if not other_snake.is_hunter:
            return True

        # Hunter vs Hunter: Must be significantly larger (5+ segment advantage)
        if other_snake.is_hunter:
            size_difference = self.size - other_snake.size
            return size_difference >= HUNTER_FEAR_MARGIN

        return False

    def eat_snake(self, other_snake: "Snake"):
        """Eat another snake and gain size"""
        if self.can_eat_snake(other_snake):
            size_gain = max(1, int(other_snake.size * HUNTER_SIZE_GAIN_RATIO))
            self._grow(size_gain)

            game_logger.log_predation(self.id, other_snake.id, size_gain)
            return True
        return False

    def get_starvation_level(self) -> float:
        """Get starvation level (0-10 seconds)"""
        time_since_food = time.time() - self.last_food_time
        return min(time_since_food, STARVATION_DEATH_TIME)

    def get_visual_color(self) -> Tuple[int, int, int]:
        """Get current visual color based on state and effects"""
        base_color = BRIGHT_RED if self.is_hunter else BRIGHT_GREEN

        # Apply effect tinting
        if self.effect_type == "speed_boost":
            base_color = CYAN
        elif self.effect_type == "slow":
            base_color = PURPLE
        elif self.effect_type == "immunity":
            base_color = GOLD

        # Apply starvation warning
        if self.starvation_warning:
            warning_color = ORANGE if self.is_hunter else YELLOW
            # Pulsing effect based on time
            pulse = abs(time.time() * STARVATION_PULSE_FREQUENCY) % 1.0
            if pulse > 0.5:
                base_color = warning_color

        return base_color

    def is_alive(self) -> bool:
        """Check if snake is still alive"""
        return not self.is_starving

    def cleanup(self):
        """Clean up snake resources"""
        if not self.is_alive():
            cause = "starvation"
        else:
            cause = "unknown"

        game_logger.log_death(self.id, cause)
