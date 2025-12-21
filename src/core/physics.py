import time
from typing import List, Dict, Tuple
from ..utils.math_utils import Vector2, clamp, circle_collision
from ..utils.constants import *


class PhysicsBody:
    """Base physics body for all moving entities"""

    def __init__(self, x: float, y: float, radius: float = 10):
        self.position = Vector2(x, y)
        self.velocity = Vector2(0, 0)
        self.acceleration = Vector2(0, 0)
        self.radius = radius
        self.max_speed = 100.0
        self.friction = 0.99
        self.mass = 1.0

    def update_physics(self, dt: float):
        """Update physics simulation"""
        # Apply acceleration to velocity
        self.velocity += self.acceleration * dt

        # Apply friction
        self.velocity *= self.friction

        # Limit speed
        if self.velocity.length() > self.max_speed:
            self.velocity = self.velocity.normalize() * self.max_speed

        # Update position
        self.position += self.velocity * dt

        # Reset acceleration for next frame
        self.acceleration = Vector2(0, 0)

    def apply_force(self, force: Vector2):
        """Apply force to the body"""
        self.acceleration += force / self.mass

    def set_velocity(self, velocity: Vector2):
        """Set velocity directly"""
        self.velocity = velocity

    def wrap_screen(self, width: int, height: int):
        """Wrap position around screen boundaries"""
        if self.position.x < 0:
            self.position.x = width
        elif self.position.x > width:
            self.position.x = 0

        if self.position.y < 0:
            self.position.y = height
        elif self.position.y > height:
            self.position.y = 0


class SpatialGrid:
    """Spatial partitioning for efficient collision detection"""

    def __init__(self, width: int, height: int, cell_size: int = 100):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = width // cell_size + 1
        self.rows = height // cell_size + 1
        self.clear()

    def clear(self):
        """Clear all entities from grid"""
        self.grid = {}

    def _get_cell_coords(self, x: float, y: float) -> Tuple[int, int]:
        """Get grid cell coordinates for position"""
        col = int(x // self.cell_size)
        row = int(y // self.cell_size)
        return (int(clamp(col, 0, self.cols - 1)), int(clamp(row, 0, self.rows - 1)))

    def insert(self, entity, x: float, y: float):
        """Insert entity into spatial grid"""
        col, row = self._get_cell_coords(x, y)
        cell_key = (col, row)

        if cell_key not in self.grid:
            self.grid[cell_key] = []
        self.grid[cell_key].append(entity)

    def get_nearby_entities(self, x: float, y: float, radius: float = 0) -> List:
        """Get entities in nearby cells"""
        nearby = []
        col, row = self._get_cell_coords(x, y)

        # Check current cell and surrounding cells
        for dc in [-1, 0, 1]:
            for dr in [-1, 0, 1]:
                check_col = col + dc
                check_row = row + dr

                if 0 <= check_col < self.cols and 0 <= check_row < self.rows:
                    cell_key = (check_col, check_row)
                    if cell_key in self.grid:
                        nearby.extend(self.grid[cell_key])

        return nearby


class PhysicsManager:
    """Manages physics simulation for all entities"""

    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.spatial_grid = SpatialGrid(screen_width, screen_height)
        self.physics_bodies: List[PhysicsBody] = []

        # Fixed timestep physics
        self.physics_timestep = PHYSICS_TIMESTEP
        self.accumulator = 0.0
        self.last_time = time.time()

    def add_body(self, body: PhysicsBody):
        """Add physics body to simulation"""
        self.physics_bodies.append(body)

    def remove_body(self, body: PhysicsBody):
        """Remove physics body from simulation"""
        if body in self.physics_bodies:
            self.physics_bodies.remove(body)

    def update(self, dt: float):
        """Update physics simulation with fixed timestep"""
        self.accumulator += dt

        # Run fixed timestep physics
        while self.accumulator >= self.physics_timestep:
            self._fixed_update(self.physics_timestep)
            self.accumulator -= self.physics_timestep

    def _fixed_update(self, dt: float):
        """Fixed timestep physics update"""
        # Clear spatial grid
        self.spatial_grid.clear()

        # Update all physics bodies
        for body in self.physics_bodies:
            body.update_physics(dt)
            body.wrap_screen(self.screen_width, self.screen_height)

            # Insert into spatial grid
            self.spatial_grid.insert(body, body.position.x, body.position.y)

    def check_collisions(self, entity, radius: float) -> List[PhysicsBody]:
        """Check collisions for an entity"""
        nearby = self.spatial_grid.get_nearby_entities(
            entity.position.x, entity.position.y, radius
        )

        collisions = []
        for other in nearby:
            if (
                other != entity
                and hasattr(other, "position")
                and hasattr(other, "radius")
            ):
                if circle_collision(
                    entity.position, radius, other.position, other.radius
                ):
                    collisions.append(other)

        return collisions

    def apply_gravity(self, center: Vector2, strength: float, radius: float):
        """Apply gravitational force to all bodies"""
        for body in self.physics_bodies:
            distance_vec = center - body.position
            distance = distance_vec.length()

            if 0 < distance < radius:
                # Inverse square law with minimum distance to prevent infinite force
                force_magnitude = strength / max(distance * distance, 100)
                force_direction = distance_vec.normalize()
                gravity_force = force_direction * force_magnitude
                body.apply_force(gravity_force)

    def apply_area_effect(
        self, center: Vector2, radius: float, effect_type: str, strength: float
    ):
        """Apply area effect to entities within radius"""
        for body in self.physics_bodies:
            distance = body.position.distance_to(center)

            if distance <= radius:
                if effect_type == "speed_boost":
                    body.max_speed *= strength
                elif effect_type == "slow_zone":
                    body.velocity *= strength
                elif effect_type == "magnetic_pull":
                    force_direction = (center - body.position).normalize()
                    magnetic_force = force_direction * strength
                    body.apply_force(magnetic_force)


class CollisionSystem:
    """Handles collision detection and response"""

    def __init__(self, physics_manager: PhysicsManager):
        self.physics_manager = physics_manager

    def check_wall_collision(
        self, position: Vector2, radius: float
    ) -> Dict[str, float]:
        """Check distance to walls"""
        return {
            "up": position.y - radius,
            "down": self.physics_manager.screen_height - (position.y + radius),
            "left": position.x - radius,
            "right": self.physics_manager.screen_width - (position.x + radius),
        }

    def is_wall_collision(self, position: Vector2, radius: float) -> bool:
        """Check if entity collides with walls"""
        distances = self.check_wall_collision(position, radius)
        return any(dist <= 0 for dist in distances.values())

    def resolve_wall_collision(self, body: PhysicsBody):
        """Resolve collision with walls by wrapping or bouncing"""
        # For now, just wrap around screen
        body.wrap_screen(
            self.physics_manager.screen_width, self.physics_manager.screen_height
        )
