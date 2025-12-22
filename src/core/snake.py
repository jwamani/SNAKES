import time
import uuid

import pygame
from pygame import Vector2

from src.utils.settings import INITIAL_SNAKE_LENGTH, NORMAL_SNAKE_BODY_COLOR, NORMAL_SNAKE_HEAD_COLOR, BASE_MAX_SPEED, \
    BASE_ACCELERATION, SNAKE_SEGMENT_RADIUS, SIZE_SPEED_PENALTY_FACTOR, SIZE_ACCEL_PENALTY_FACTOR, WALL_BEHAVIOR, \
    SCREEN_WIDTH, SCREEN_HEIGHT, DEAD_SNAKE_COLOR


class Snake:
    def __init__(
            self,
            initial_pos_x,
            initial_pos_y,
            color=None,
            /,
            initial_length=INITIAL_SNAKE_LENGTH
    ):
        self.id = str(uuid.uuid4())[:8]
        self.body_segments: list[Vector2] = []
        self.head_position = Vector2(initial_pos_x, initial_pos_y)

        self.body_color = NORMAL_SNAKE_BODY_COLOR
        self.head_color = NORMAL_SNAKE_HEAD_COLOR

        if color:
            self.body_color = color
            self.head_color = (
                min(255, color[0] + 20),
                min(255, color[1] + 20),
                min(255, color[2] + 20)
            )
        self.initial_length = initial_length

        self.velocity = Vector2(0,0)
        self.max_speed = BASE_MAX_SPEED
        self.acceleration_rate = BASE_ACCELERATION

        self.size = initial_length # no of segments with head
        self.is_dead = False
        self.alive = True

        # init body; segments overlap by half to give a continuous look
        for i in range(self.initial_length):
            self.body_segments.append(
                    Vector2(
                            self.head_position.x - i * SNAKE_SEGMENT_RADIUS * 1.0,
                            self.head_position.y
                    )
            )
        if self.body_segments:
            self.head_position = self.body_segments[0]

    def update_dynamic_properties(self):
        """update speed and acceleration based on size"""
        self.max_speed = BASE_MAX_SPEED / (
                1 + (self.size - self.initial_length) * SIZE_SPEED_PENALTY_FACTOR
        )
        self.acceleration_rate = BASE_ACCELERATION / (
                1 + (self.size - self.initial_length) * SIZE_ACCEL_PENALTY_FACTOR
        )
        self.max_speed = max(0.5, self.max_speed)
        self.acceleration_rate = max(0.05, self.acceleration_rate)

    def move(self,
             target_direction: Vector2,
             /,
             nearest_food=None,
             nearest_hunter=None,
             min_food_distance=None,
             min_hunter_distance=None,
             dt=1/60, # for energy calculations
             is_sprinting=False
    ):
        if self.is_dead:
            return

        if target_direction and target_direction.length_squared() > 0:
            current_max_speed = self.max_speed * 1.0 # TODO: energy_speed_multiplier
            if is_sprinting:
                current_max_speed *= 2.0 # speed boost

            desired_velocity = target_direction.normalize() * current_max_speed
            steering = desired_velocity - self.velocity
            if steering.length() > 0:
                steering = steering.normalize() * self.acceleration_rate
            self.velocity += steering

        final_max_speed = self.max_speed * 1.0 # TODO: energy_speed_multiplier
        if is_sprinting:
            final_max_speed *= 2.0

        if self.velocity.length_squared() > final_max_speed**2:
            self.velocity.scale_to_length(final_max_speed)

        new_head_position = self.head_position + self.velocity

        # move body segments
        self.body_segments.insert(0, new_head_position)
        if len(self.body_segments) > self.size:
            self.body_segments.pop()

        self.head_position = self.body_segments[0]
        self.handle_screen_wrap()

    def grow(self, amount=1):
        if self.is_dead:
            return
        self.size += amount
        self.update_dynamic_properties()

    def handle_screen_wrap(self) :
        if self.is_dead :
            return

        if WALL_BEHAVIOR == "wraparound" :
            wrapped = False
            if (
                    self.head_position.x > SCREEN_WIDTH + SNAKE_SEGMENT_RADIUS
            ) :  # Allow going slightly off before wrap
                self.head_position.x = -SNAKE_SEGMENT_RADIUS
                wrapped = True
            elif self.head_position.x < -SNAKE_SEGMENT_RADIUS :
                self.head_position.x = SCREEN_WIDTH + SNAKE_SEGMENT_RADIUS
                wrapped = True
            if self.head_position.y > SCREEN_HEIGHT + SNAKE_SEGMENT_RADIUS :
                self.head_position.y = -SNAKE_SEGMENT_RADIUS
                wrapped = True
            elif self.head_position.y < -SNAKE_SEGMENT_RADIUS :
                self.head_position.y = SCREEN_HEIGHT + SNAKE_SEGMENT_RADIUS
                wrapped = True

            if wrapped :
                self.body_segments[0] = self.head_position

        elif WALL_BEHAVIOR == "destructive" :
            # Check if center of head is out of bounds
            if not (
                    0 <= self.head_position.x <= SCREEN_WIDTH
                    and 0 <= self.head_position.y <= SCREEN_HEIGHT
            ) :
                self.die(reason="hit wall")

    def die(self, reason="Unkown"):
        if not self.is_dead:
            self.is_dead = True
            self.death_time = time.time()
            self.body_color = DEAD_SNAKE_COLOR
            self.head_color = DEAD_SNAKE_COLOR

    def draw(self, screen, active_effects=None):
        if self.is_dead and len(self.body_segments) == 0:
            return

        # segments first
        for segment_pos in reversed(self.body_segments):
            if self.is_dead:
                color_to_use = DEAD_SNAKE_COLOR
            else:
                color_to_use = self.body_color
            pygame.draw.circle(
                    screen,
                    color_to_use,
                    (int(segment_pos.x), int(segment_pos.y)),
                    SNAKE_SEGMENT_RADIUS
            )
            inner_color_detail = (
                    max(0, color_to_use[0] - 30),
                    max(0, color_to_use[1] - 30),
                    max(0, color_to_use[2] - 30),
            )
            pygame.draw.circle(
                    screen,
                    inner_color_detail,
                    (int(segment_pos.x), int(segment_pos.y)),
                    SNAKE_SEGMENT_RADIUS - 3
            )

        # draw head on top
        if self.body_segments:
            head_draw_pos = self.body_segments[0]
            
            if self.is_dead:
                actual_head_color = DEAD_SNAKE_COLOR
            else:
                actual_head_color = self.head_color
            pygame.draw.circle(
                    screen,
                    actual_head_color,
                    (int(head_draw_pos.x), int(head_draw_pos.y)),
                    SNAKE_SEGMENT_RADIUS
            )
            # inner circle for head
            inner_head_detail = (
                    max(0, actual_head_color[0] - 30),
                    max(0, actual_head_color[1] - 30),
                    max(0, actual_head_color[2] - 30),
            )
            pygame.draw.circle(
                    screen,
                    inner_head_detail,
                    (int(head_draw_pos.x), int(head_draw_pos.y)),
                    SNAKE_SEGMENT_RADIUS - 3
            )

            # draw eyes
            if not self.is_dead and self.velocity.length_squared() > 0:
                direction_vector = self.velocity.normalize()
                perp_vector = Vector2(-direction_vector.y, direction_vector.x) * (
                        SNAKE_SEGMENT_RADIUS * 0.4
                )
                eye_offset_forward = direction_vector * (SNAKE_SEGMENT_RADIUS * 0.3)
                eye1_pos = head_draw_pos + eye_offset_forward + perp_vector
                eye2_pos = head_draw_pos + eye_offset_forward - perp_vector

                eye_radius = SNAKE_SEGMENT_RADIUS * 0.25
                pupil_radius = eye_radius * 0.5

                pygame.draw.circle(
                        screen,
                        (255, 255, 255),
                        (int(eye1_pos.x), int(eye1_pos.y)),
                        int(eye_radius)
                )
                pygame.draw.circle(
                        screen,
                        (255, 255, 255),
                        (int(eye2_pos.x), int(eye2_pos.y)),
                        int(eye_radius)
                )
                pygame.draw.circle(
                        screen,
                        (0, 0, 0),
                        (int( eye1_pos.x ), int( eye1_pos.y )),
                        int( pupil_radius ),
                )
                pygame.draw.circle(
                        screen,
                        (0, 0, 0),
                        (int( eye2_pos.x ), int( eye2_pos.y )),
                        int( pupil_radius ),
                )

