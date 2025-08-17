import pygame
import time
import random
from typing import List, Optional

from utils.math_utils import Vector2, vector2_to_int_tuple
from utils.constants import *
from utils.logger import game_logger
from utils.config import config
from core.physics import PhysicsManager, CollisionSystem
from core.snake import Snake
from core.food import FoodManager


class GameEngine:
    """Main game engine that coordinates all systems"""

    def __init__(
        self,
        screen_width: int = SCREEN_WIDTH,
        screen_height: int = SCREEN_HEIGHT,
        fps: int = FPS,
    ):
        # Display setup
        self.winner = None
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.fps = fps
        self.screen = pygame.display.set_mode((screen_width, screen_height))
        pygame.display.set_caption("SNAIKS - Snake Battle Royale AI")
        self.clock = pygame.time.Clock()

        # Game systems
        self.physics_manager = PhysicsManager(screen_width, screen_height)
        self.collision_system = CollisionSystem(self.physics_manager)
        self.food_manager = FoodManager(screen_width, screen_height)

        # Game entities
        self.snakes: List[Snake] = []

        # Game state
        self.running = True
        self.paused = False

        # Performance tracking
        self.frame_count = 0
        self.last_fps_time = time.time()

        # Initialize game
        self._initialize_game()

    def _initialize_game(self):
        """Initialize game with starting snakes and food"""
        # Spawn initial snakes
        initial_snake_count = config.get("game", "initial_snakes", INITIAL_SNAKE_COUNT)
        for i in range(initial_snake_count):
            self._spawn_snake()

        # Spawn some initial food
        for _ in range(7):
            self.food_manager._spawn_food()

        game_logger.log_game_event(
            "GAME_INIT",
            details=f"snakes={len(self.snakes)} food={len(self.food_manager.foods)}",
        )

    def _spawn_snake(self):
        """Spawn a new snake at random location"""
        # Random spawn position (away from edges)
        margin = 100
        x = random.uniform(margin, self.screen_width - margin)
        y = random.uniform(margin, self.screen_height - margin)

        # Create snake
        snake = Snake(x, y)
        self.snakes.append(snake)
        self.physics_manager.add_body(snake.physics_body)

        return snake

    def run(self):
        """Main game loop"""
        last_time = time.time()

        while self.running:
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time

            # Handle events
            self._handle_events()

            if not self.paused:
                # Update game systems
                self._update(dt)

                # Render
                self._render()

                # Performance tracking
                self._track_performance(dt)

            # Maintain target FPS
            self.clock.tick(self.fps)

        self._cleanup()

    def _handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self._restart_game()
                elif event.key == pygame.K_s:
                    self._spawn_snake()
                elif event.key == pygame.K_f:
                    #TODO: spawn food
                    ...

    def _update(self, dt: float):
        """Update all game systems"""
        # Update physics
        self.physics_manager.update(dt)

        # Update snakes
        for snake in self.snakes[:]:  # Copy list to allow removal
            snake.update(dt)

            # Check if snake died
            if not snake.is_alive():
                self._remove_snake(snake)
                continue

            # Basic AI: move toward nearest food
            self._update_snake_ai(snake)

            # Check food collisions
            self._check_food_collisions(snake)

            # Check snake collisions
            self._check_snake_collisions(snake)

        # Update food system
        self.food_manager.update(dt)

        # Respawn snakes if needed
        if len(self.snakes) < config.get("game", "initial_snakes", INITIAL_SNAKE_COUNT):
            if random.random() < 0.01:  # 1% chance per frame
                self._spawn_snake()

    def _update_snake_ai(self, snake: Snake):
        """Advanced AI for snake movement with strategic decision making"""
        if snake.is_hunter:
            self._update_hunter_ai(snake)
        else:
            self._update_normal_snake_ai(snake)

    def _update_hunter_ai(self, snake: Snake):
        """Strategic AI for hunter snakes - balance between hunting prey and eating food"""
        # Find nearest food
        nearest_food, food_distance = self.food_manager.get_nearest_food(
            snake.head_position
        )

        # Find nearest prey (edible snake)
        nearest_prey, prey_distance = self._find_nearest_prey(snake)

        # Calculate decision factors
        starvation_level = snake.get_starvation_level()
        energy_urgency = starvation_level / STARVATION_WARNING_TIME  # 0.0 to 1.25+

        # Decision making logic
        target = None
        speed_multiplier = 1.0

        if energy_urgency > 0.8:  # Critical starvation - prioritize food
            if nearest_food:
                target = nearest_food.position
                speed_multiplier = 1.3  # Desperate speed boost

        elif nearest_prey and prey_distance < 150:  # Prey is close - worth hunting
            # Calculate hunting priority based on multiple factors
            prey_value = self._calculate_prey_value(snake, nearest_prey, prey_distance)
            food_value = (
                self._calculate_food_value(snake, nearest_food, food_distance)
                if nearest_food
                else 0
            )

            if prey_value > food_value:
                target = nearest_prey.head_position
                speed_multiplier = 1.1  # Hunting speed boost
            elif nearest_food:
                target = nearest_food.position
                speed_multiplier = 0.9  # Casual food gathering

        elif nearest_food:  # Default to food if no good hunting opportunities
            target = nearest_food.position
            speed_multiplier = 1.0

        # Execute movement decision
        if target:
            snake.move_toward(target, speed_multiplier)
        else:
            self._apply_exploration_movement(snake)

    def _update_normal_snake_ai(self, snake: Snake):
        """AI for normal snakes - focus on food while avoiding hunters"""
        # Find nearest food
        nearest_food, food_distance = self.food_manager.get_nearest_food(
            snake.head_position
        )

        # Check for nearby hunters (danger avoidance)
        nearest_hunter, hunter_distance = self._find_nearest_hunter(snake)

        # Decision making
        if nearest_hunter and hunter_distance < 100:  # Hunter nearby - evasion mode
            if self._can_escape_hunter(snake, nearest_hunter):
                # Try to escape
                escape_direction = self._calculate_escape_direction(
                    snake, nearest_hunter
                )
                snake.set_direction(escape_direction)
                force = snake.direction * SNAKE_ACCELERATION * 1.2  # Panic speed
                snake.physics_body.apply_force(force)
            elif nearest_food and food_distance < 80:  # Try to reach food quickly
                snake.move_toward(nearest_food.position, 1.3)
            else:
                self._apply_exploration_movement(snake)

        elif nearest_food:  # Safe food gathering
            snake.move_toward(nearest_food.position, 1.0)

        else:  # Exploration
            self._apply_exploration_movement(snake)

    def _find_nearest_prey(self, hunter_snake: Snake) -> tuple[Optional[Snake], float]:
        """Find the nearest edible snake for a hunter"""
        nearest_prey: Optional[Snake] = None
        min_distance = float("inf")

        for other_snake in self.snakes:
            if other_snake == hunter_snake:
                continue

            if hunter_snake.can_eat_snake(other_snake):
                distance = hunter_snake.head_position.distance_to(
                    other_snake.head_position
                )
                if distance < min_distance:
                    min_distance = distance
                    nearest_prey = other_snake

        return (nearest_prey, min_distance) if nearest_prey else (None, float("inf"))

    def _find_nearest_hunter(self, normal_snake: Snake) -> tuple:
        """Find the nearest hunter that can eat this snake"""
        nearest_hunter = None
        min_distance = float("inf")

        for other_snake in self.snakes:
            if other_snake == normal_snake or not other_snake.is_hunter:
                continue

            if other_snake.can_eat_snake(normal_snake):
                distance = normal_snake.head_position.distance_to(
                    other_snake.head_position
                )
                if distance < min_distance:
                    min_distance = distance
                    nearest_hunter = other_snake

        return nearest_hunter, min_distance if nearest_hunter else (None, float("inf"))

    def _calculate_prey_value(
        self, hunter: Snake, prey: Snake, distance: float
    ) -> float:
        """Calculate the value of hunting a specific prey"""
        if not prey:
            return 0.0

        # Base value from size gain
        size_gain = max(1, int(prey.size * HUNTER_SIZE_GAIN_RATIO))
        value = size_gain * 10  # Base points per segment gained

        # Distance penalty (closer is better)
        distance_penalty = distance / 100.0  # Penalty increases with distance
        value -= distance_penalty

        # Prey speed factor (slower prey is easier to catch)
        # cant hunt a snake bigger than self
        # if prey.size > hunter.size:  # Large prey is slower
        #     value += 5

        # Special food effects on prey
        if prey.effect_type == "slow":
            value += 8  # Easy target
        elif prey.effect_type == "speed_boost":
            value -= 5  # Hard to catch

        # Energy consideration (hungrier hunters value prey more)
        hunger_multiplier = 1.0 + (
            hunter.get_starvation_level() / STARVATION_WARNING_TIME
        )
        value *= hunger_multiplier

        return max(0, value)

    def _calculate_food_value(self, snake: Snake, food, distance: float) -> float:
        """Calculate the value of going for food"""
        if not food:
            return 0.0

        # Base value
        value = 5  # Basic food value

        # Special food bonus
        if food.type != NORMAL_FOOD:
            value += 8

        # Distance penalty
        distance_penalty = distance / 50.0
        value -= distance_penalty

        # Starvation urgency (food becomes more valuable when starving)
        starvation_level = snake.get_starvation_level()
        if starvation_level > STARVATION_WARNING_TIME * 0.5:
            urgency_multiplier = 1.0 + (starvation_level / STARVATION_WARNING_TIME)
            value *= urgency_multiplier

        return max(0, value)

    def _can_escape_hunter(self, snake: Snake, hunter: Snake) -> bool:
        """Check if snake can potentially escape from hunter"""
        # If snake is faster or has immunity, it can escape
        return (
            snake.physics_body.max_speed > hunter.physics_body.max_speed
            or snake.effect_type == "immunity"
        )

    def _calculate_escape_direction(self, snake: Snake, hunter: Snake) -> Vector2:
        """Calculate best escape direction from a hunter"""
        # Direction away from hunter
        escape_vector = snake.head_position - hunter.head_position

        if escape_vector.length() > 0:
            escape_direction = escape_vector.normalize()

            # Add some randomness to avoid predictable movement
            random_offset = Vector2(
                random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3)
            )
            escape_direction = (escape_direction + random_offset).normalize()

            return escape_direction
        else:
            # Random direction if too close
            return Vector2(random.uniform(-1, 1), random.uniform(-1, 1)).normalize()

    def _apply_exploration_movement(self, snake: Snake):
        """Apply random exploration movement when no clear target"""
        if (
            random.random() < 0.15
        ):  # Change direction more frequently (15% chance per frame)
            # Generate random direction
            random_direction = Vector2(
                random.uniform(-1, 1), random.uniform(-1, 1)
            ).normalize()
            snake.set_direction(random_direction)

        # Apply current direction with consistent force
        force = snake.direction * SNAKE_ACCELERATION * 0.7  # Reduced for exploration
        snake.physics_body.apply_force(force)

    def _check_food_collisions(self, snake: Snake):
        """Check and handle snake-food collisions"""
        food = self.food_manager.check_food_collision(
            snake.head_position,
            snake.head_segment.size if snake.head_segment else SNAKE_SEGMENT_SIZE,
        )

        if food:
            snake.eat_food(food.type)
            self.food_manager.remove_food(food)

    def _check_snake_collisions(self, snake: Snake):
        """Check and handle snake-snake collisions"""
        if not snake.is_hunter:
            return

        # Check collisions with other snakes
        for other_snake in self.snakes:
            if other_snake == snake:
                continue

            # Check if hunter head is close enough to prey
            head_distance = snake.head_position.distance_to(other_snake.head_position)
            collision_distance = (
                SNAKE_SEGMENT_SIZE * 1.5
            )  # More lenient collision detection

            # Also check collision with any body segment of the prey
            prey_collision = False
            if head_distance <= collision_distance:
                prey_collision = True
            else:
                # Check collision with any segment of the prey snake
                for segment in other_snake.segments:
                    segment_distance = snake.head_position.distance_to(segment.position)
                    if segment_distance <= collision_distance:
                        prey_collision = True
                        break

            # If collision detected and hunter can eat the prey
            if prey_collision and snake.can_eat_snake(other_snake):
                if snake.eat_snake(other_snake):
                    self._remove_snake(other_snake)
                    break

    def _remove_snake(self, snake: Snake):
        """Remove snake from game"""
        if snake in self.snakes:
            snake.cleanup()
            self.snakes.remove(snake)
            self.physics_manager.remove_body(snake.physics_body)

    def _render(self):
        """Render the game"""
        # Clear screen
        self.screen.fill(BLACK)

        # Draw food
        self._draw_food()

        # Draw snakes
        self._draw_snakes()

        # Draw UI
        self._draw_ui()

        # Update display
        pygame.display.flip()

    def _draw_food(self):
        """Draw all food items"""
        for food in self.food_manager.foods:
            color = food.get_color()
            size = int(food.get_visual_size())
            pos = vector2_to_int_tuple(food.position)

            pygame.draw.circle(self.screen, color, pos, size)

            # Draw glow for special food
            if food.type != NORMAL_FOOD:
                glow_color = tuple(min(255, c + 50) for c in color)
                pygame.draw.circle(self.screen, glow_color, pos, size + 2, 1)

    def _draw_snakes(self):
        """Draw all snakes exactly like reference implementation"""
        for snake in self.snakes:
            if not snake.segments:
                continue

            color = snake.get_visual_color()

            # Step 1: Draw connecting lines between segments first (reference implementation)
            if len(snake.segments) > 1:
                for i in range(len(snake.segments) - 1):
                    start_pos = vector2_to_int_tuple(snake.segments[i].position)
                    end_pos = vector2_to_int_tuple(snake.segments[i + 1].position)

                    # Draw thick line between segments using same color as body (reference style)
                    line_width = SNAKE_SEGMENT_SIZE
                    pygame.draw.line(self.screen, color, start_pos, end_pos, line_width)

            # Step 2: Draw body segments on top of connecting lines
            for i, segment in enumerate(snake.segments):
                pos = vector2_to_int_tuple(segment.position)

                if i == 0:  # Head segment (reference style)
                    # Draw head circle
                    pygame.draw.circle(self.screen, color, pos, SNAKE_SEGMENT_SIZE)
                    # Inner circle for head detail
                    inner_head_detail = (
                        max(0, color[0] - 30),
                        max(0, color[1] - 30),
                        max(0, color[2] - 30),
                    )
                    pygame.draw.circle(
                        self.screen, inner_head_detail, pos, SNAKE_SEGMENT_SIZE - 3
                    )

                    # Draw eyes if moving (reference implementation)
                    if (
                        snake.is_alive()
                        and snake.physics_body.velocity.length_squared() > 0
                    ):
                        direction_vector = snake.physics_body.velocity.normalize()
                        perp_vector = Vector2(
                            -direction_vector.y, direction_vector.x
                        ) * (SNAKE_SEGMENT_SIZE * 0.4)
                        eye_offset_forward = direction_vector * (
                            SNAKE_SEGMENT_SIZE * 0.3
                        )

                        eye1_pos = (
                            Vector2(pos[0], pos[1]) + eye_offset_forward + perp_vector
                        )
                        eye2_pos = (
                            Vector2(pos[0], pos[1]) + eye_offset_forward - perp_vector
                        )

                        eye_radius = int(SNAKE_SEGMENT_SIZE * 0.25)
                        pupil_radius = int(eye_radius * 0.5)

                        # White eye backgrounds
                        pygame.draw.circle(
                            self.screen,
                            (255, 255, 255),
                            (int(eye1_pos.x), int(eye1_pos.y)),
                            eye_radius,
                        )
                        pygame.draw.circle(
                            self.screen,
                            (255, 255, 255),
                            (int(eye2_pos.x), int(eye2_pos.y)),
                            eye_radius,
                        )
                        # Black pupils
                        pygame.draw.circle(
                            self.screen,
                            (0, 0, 0),
                            (int(eye1_pos.x), int(eye1_pos.y)),
                            pupil_radius,
                        )
                        pygame.draw.circle(
                            self.screen,
                            (0, 0, 0),
                            (int(eye2_pos.x), int(eye2_pos.y)),
                            pupil_radius,
                        )

                else:  # Body segments (reference style)
                    # Draw body segment
                    pygame.draw.circle(self.screen, color, pos, SNAKE_SEGMENT_SIZE)
                    # Inner circle for body detail
                    inner_color_detail = (
                        max(0, color[0] - 30),
                        max(0, color[1] - 30),
                        max(0, color[2] - 30),
                    )
                    pygame.draw.circle(
                        self.screen, inner_color_detail, pos, SNAKE_SEGMENT_SIZE - 3
                    )

    def _draw_ui(self):
        """Draw user interface"""
        # Create font if needed
        if not hasattr(self, "font"):
            self.font = pygame.font.Font(None, 24)

        # Display game info
        hunter_count = sum(1 for snake in self.snakes if snake.is_hunter)
        normal_count = len(self.snakes) - hunter_count

        info_lines = [
            f"Total Snakes: {len(self.snakes)}",
            f"Hunters: {hunter_count} | Normal: {normal_count}",
            f"Food: {len(self.food_manager.foods)}",
            f"FPS: {self.clock.get_fps():.1f}",
        ]

        y_offset = 10
        for line in info_lines:
            text_surface = self.font.render(line, True, WHITE)
            self.screen.blit(text_surface, (10, y_offset))
            y_offset += 25

        # Hunter status display (show starvation levels)
        if hunter_count > 0:
            y_offset += 10
            hunter_title = self.font.render("Hunter Status:", True, BRIGHT_RED)
            self.screen.blit(hunter_title, (10, y_offset))
            y_offset += 20

            for i, snake in enumerate(
                [s for s in self.snakes if s.is_hunter][:3]
            ):  # Show max 3
                starvation = snake.get_starvation_level()
                urgency = (
                    "CRITICAL"
                    if starvation > 6
                    else "HUNGRY" if starvation > 3 else "FED"
                )
                status_text = f"H{i+1}: Size {snake.size} | {urgency}"
                color = RED if starvation > 6 else ORANGE if starvation > 3 else GREEN
                status_surface = self.font.render(status_text, True, color)
                self.screen.blit(status_surface, (20, y_offset))
                y_offset += 18

        # Instructions
        instructions = ["ESC: Quit", "SPACE: Pause", "R: Restart", "S: Spawn Snake"]

        y_offset = self.screen_height - (len(instructions) * 25) - 10
        for instruction in instructions:
            text_surface = self.font.render(instruction, True, WHITE)
            self.screen.blit(text_surface, (10, y_offset))
            y_offset += 25

    def _track_performance(self, dt: float):
        """Track and log performance metrics"""
        self.frame_count += 1

        # Log performance every second
        current_time = time.time()
        if current_time - self.last_fps_time >= 1.0:
            entity_count = len(self.snakes) + len(self.food_manager.foods)
            game_logger.log_performance(dt, entity_count)
            self.last_fps_time = current_time

    def _restart_game(self):
        """Restart the game"""
        # Clear all entities
        self.snakes.clear()
        self.food_manager.clear_all_food()

        # Reinitialize
        self._initialize_game()

        game_logger.log_game_event("GAME_RESTART")

    def _cleanup(self):
        """Cleanup game resources"""
        game_logger.log_game_event("GAME_SHUTDOWN")

        # Cleanup all snakes
        for snake in self.snakes:
            snake.cleanup()
