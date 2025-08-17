# SNAIKS Game Constants

# Screen Configuration
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Colors (RGB tuples)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 150, 0)
BRIGHT_GREEN = (50, 200, 50)
RED = (255, 250, 50)
DARK_RED = (150, 0, 0)
BRIGHT_RED = (200, 50, 50)
CYAN = (0, 255, 255)
LIGHT_CYAN = (100, 255, 255)
PURPLE = (128, 0, 128)
DARK_PURPLE = (80, 0, 80)
ORANGE = (255, 165, 0)
GOLD = (255, 215, 0)
PINK = (255, 20, 147)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 67, 33)
YELLOW = (255, 255, 0)

# Snake Configuration (matching reference implementation exactly)
SNAKE_INITIAL_SIZE = 3
SNAKE_SEGMENT_SIZE = 8  # Exact match to reference SNAKE_SEGMENT_RADIUS
SNAKE_SEGMENT_SPACING = 5  # Tight spacing for connected appearance
SNAKE_BASE_SPEED = 150  # Reference BASE_MAX_SPEED value
SNAKE_MAX_SPEED = 300  # Higher max for variety
SNAKE_ACCELERATION = 200  # Reference BASE_ACCELERATION value
SNAKE_FRICTION = 0.99  # Very high friction for smooth control like reference

# Hunter Configuration
HUNTER_EVOLUTION_FOOD_COUNT = 6  # Easier to become hunter for more action
HUNTER_SIZE_GAIN_RATIO = 0.33  # Gain 1/3 of prey's size
HUNTER_FEAR_MARGIN = 5  # Size difference needed for hunter vs hunter combat

# Food Configuration
FOOD_SIZE = 6
FOOD_SPAWN_RATE = 2.0  # seconds between spawns
MAX_FOOD_ON_SCREEN = 15
SPECIAL_FOOD_CHANCE = 0.15  # 15% chance for special food

# Starvation Configuration
STARVATION_WARNING_TIME = 8.0  # seconds
STARVATION_DEATH_TIME = 10.0  # seconds
STARVATION_PULSE_FREQUENCY = 8  # Hz

# Special Food Effects
SPEED_BOOST_MULTIPLIER = 2.5
SPEED_BOOST_DURATION = 6.0
SLOW_EFFECT_MULTIPLIER = 0.4
SLOW_EFFECT_DURATION = 10.0
IMMUNITY_DURATION = 5.0
GROWTH_FOOD_SIZE_INCREASE = 3
SHRINK_FOOD_SIZE_DECREASE = 2
SHRINK_FOOD_MIN_SIZE = 2

# Physics Configuration
GRAVITY_STRENGTH = 50
PHYSICS_TIMESTEP = 1 / 120  # High precision physics
COLLISION_TOLERANCE = 2

# Visual Effects
PULSE_FREQUENCY = 8  # Hz for various pulsing effects
PARTICLE_LIFETIME = 2.0  # seconds

# Game Configuration
INITIAL_SNAKE_COUNT = 1
MAX_SNAKES = 20
RESPAWN_DELAY = 3.0  # seconds before respawn

# Directions
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = [UP, DOWN, LEFT, RIGHT]
DIRECTION_NAMES = ["UP", "DOWN", "LEFT", "RIGHT"]

# Special Food Types
NORMAL_FOOD = 0
SPEED_BOOST_FOOD = 1
SLOW_FOOD = 2
IMMUNITY_FOOD = 3
GROWTH_FOOD = 4
SHRINK_FOOD = 5

FOOD_TYPE_COLORS = {
    NORMAL_FOOD: WHITE,
    SPEED_BOOST_FOOD: CYAN,
    SLOW_FOOD: PURPLE,
    IMMUNITY_FOOD: GOLD,
    GROWTH_FOOD: ORANGE,
    SHRINK_FOOD: PINK,
}
