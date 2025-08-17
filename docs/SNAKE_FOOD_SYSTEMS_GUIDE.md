# SNAKE & FOOD SYSTEMS DEVELOPER GUIDE

## Overview

This guide provides comprehensive documentation for editing snake and food systems in the SNAIKS game. It covers all files, functions, calculations, and configuration parameters.

---

## 🐍 SNAKE SYSTEM

### Core Files

- `src/core/snake.py` - Main snake entity class
- `src/core/game_engine.py` - Snake AI and game logic
- `src/utils/constants.py` - Configuration parameters

### Snake Class Structure (`src/core/snake.py`)

#### Core Properties

```python
class Snake:
    self.id                    # Unique identifier
    self.physics_body          # Physics simulation body
    self.segments              # List of SnakeSegment objects
    self.size                  # Current snake size (segment count)
    self.is_hunter             # Boolean: hunter status
    self.food_eaten            # Counter for evolution tracking
    self.head_path             # Path tracking for segment following
    self.effect_type           # Current special effect
    self.starvation_warning    # Boolean: starvation status
```

#### Movement & Physics

**Speed Calculation** (`_update_speed_by_size()`)

```python
# Location: lines 98-111
size_penalty_factor = 0.05  # How much size affects speed
initial_length = SNAKE_INITIAL_SIZE
base_speed = SNAKE_BASE_SPEED / (1 + (self.size - initial_length) * size_penalty_factor)
base_speed = max(50, base_speed)  # Minimum speed limit

# Hunter penalty
if self.is_hunter:
    base_speed *= 0.9  # 10% speed reduction
```

**Movement Constants** (`src/utils/constants.py`)

```python
SNAKE_BASE_SPEED = 150        # Base movement speed
SNAKE_MAX_SPEED = 300         # Maximum possible speed
SNAKE_ACCELERATION = 200      # How fast snakes accelerate
SNAKE_FRICTION = 0.98         # Movement smoothness (higher = smoother)
SNAKE_SEGMENT_SIZE = 8        # Visual size of segments
SNAKE_SEGMENT_SPACING = 8     # Distance between segments
```

**Segment Following System** (`_update_segments()`)

```python
# Location: lines 153-174
for i in range(1, len(self.segments)):
    distance_back = i * SNAKE_SEGMENT_SIZE * 1.0  # Spacing calculation
    target_pos = self._get_path_position(distance_back)
    if target_pos:
        follow_speed = 0.98  # Responsiveness (0.0-1.0)
        self.segments[i].position = self.segments[i].position.lerp(target_pos, follow_speed)
```

#### Hunter System

**Evolution Trigger** (`_check_hunter_transformation()`)

```python
# Location: lines 230-233
if not self.is_hunter and self.food_eaten >= HUNTER_EVOLUTION_FOOD_COUNT:
    self._transform_to_hunter()

# Configuration in constants.py
HUNTER_EVOLUTION_FOOD_COUNT = 6  # Food needed to become hunter
```

**Hunter Abilities** (`can_eat_snake()`)

```python
# Location: lines 309-325
# Hunter vs Normal: Always can eat
if not other_snake.is_hunter:
    return True

# Hunter vs Hunter: Size difference required
if other_snake.is_hunter:
    size_difference = self.size - other_snake.size
    return size_difference >= HUNTER_FEAR_MARGIN  # Default: 5 segments

# Configuration
HUNTER_FEAR_MARGIN = 5           # Size advantage needed
HUNTER_SIZE_GAIN_RATIO = 0.33    # Gain 33% of eaten snake's size
```

#### Growth System

**Growth Function** (`_grow()`)

```python
# Location: lines 270-280
def _grow(self, amount: int):
    for _ in range(amount):
        if self.segments:
            tail_segment = self.segments[-1]
            new_segment = SnakeSegment(tail_segment.position.copy())
            self.segments.append(new_segment)
            self.size += 1
    self._update_speed_by_size()  # Recalculate speed
```

#### Starvation System

**Starvation Logic** (`_update_starvation()`)

```python
# Location: lines 210-222
time_since_food = current_time - self.last_food_time

# Warning threshold
if time_since_food >= STARVATION_WARNING_TIME and not self.starvation_warning:
    self.starvation_warning = True

# Death threshold
if time_since_food >= STARVATION_DEATH_TIME:
    self.is_starving = True

# Configuration in constants.py
STARVATION_WARNING_TIME = 8.0    # Seconds until warning
STARVATION_DEATH_TIME = 10.0     # Seconds until death
```

#### Visual Effects

**Color System** (`get_visual_color()`)

```python
# Location: lines 354-375
base_color = BRIGHT_RED if self.is_hunter else BRIGHT_GREEN

# Effect colors
if self.effect_type == "speed_boost":
    base_color = CYAN
elif self.effect_type == "slow":
    base_color = PURPLE
elif self.effect_type == "immunity":
    base_color = GOLD

# Starvation warning (pulsing effect)
if self.starvation_warning:
    warning_color = ORANGE if self.is_hunter else YELLOW
    pulse = abs(time.time() * STARVATION_PULSE_FREQUENCY) % 1.0
    if pulse > 0.5:
        base_color = warning_color
```

### Snake AI System (`src/core/game_engine.py`)

#### AI Decision Making

**Hunter AI** (`_update_hunter_ai()`)

```python
# Location: lines 150-185
# Key decision factors:
starvation_level = snake.get_starvation_level()
energy_urgency = starvation_level / STARVATION_WARNING_TIME

# Priority logic:
if energy_urgency > 0.8:          # Critical starvation
    target = nearest_food.position
    speed_multiplier = 1.3
elif nearest_prey and prey_distance < 150:  # Hunting opportunity
    prey_value = self._calculate_prey_value(snake, nearest_prey, prey_distance)
    food_value = self._calculate_food_value(snake, nearest_food, food_distance)
    # Choose higher value target
```

**Prey Value Calculation** (`_calculate_prey_value()`)

```python
# Location: lines 238-270
size_gain = max(1, int(prey.size * HUNTER_SIZE_GAIN_RATIO))
value = size_gain * 10  # Base points per segment

# Distance penalty
distance_penalty = distance / 100.0
value -= distance_penalty

# Effect modifiers
if prey.effect_type == "slow":
    value += 8  # Easy target
elif prey.effect_type == "speed_boost":
    value -= 5  # Hard to catch

# Hunger multiplier
hunger_multiplier = 1.0 + (hunter.get_starvation_level() / STARVATION_WARNING_TIME)
value *= hunger_multiplier
```

**Normal Snake AI** (`_update_normal_snake_ai()`)

```python
# Location: lines 187-210
# Danger avoidance
if nearest_hunter and hunter_distance < 100:
    if self._can_escape_hunter(snake, nearest_hunter):
        escape_direction = self._calculate_escape_direction(snake, nearest_hunter)
        force = snake.direction * SNAKE_ACCELERATION * 1.2  # Panic speed
```

### Snake Rendering (`src/core/game_engine.py`)

**Drawing System** (`_draw_snakes()`)

```python
# Location: lines 463-540
# Step 1: Draw connecting lines between segments
for i in range(len(snake.segments) - 1):
    start_pos = vector2_to_int_tuple(snake.segments[i].position)
    end_pos = vector2_to_int_tuple(snake.segments[i + 1].position)
    line_width = SNAKE_SEGMENT_SIZE
    pygame.draw.line(self.screen, color, start_pos, end_pos, line_width)

# Step 2: Draw segments on top
for i, segment in enumerate(snake.segments):
    pygame.draw.circle(self.screen, color, pos, SNAKE_SEGMENT_SIZE)
    # Inner circle for depth
    inner_color = (max(0, color[0]-30), max(0, color[1]-30), max(0, color[2]-30))
    pygame.draw.circle(self.screen, inner_color, pos, SNAKE_SEGMENT_SIZE - 3)
```

**Eye System** (Head segment only)

```python
# Direction-based eyes
direction_vector = snake.physics_body.velocity.normalize()
perp_vector = Vector2(-direction_vector.y, direction_vector.x) * (SNAKE_SEGMENT_SIZE * 0.4)
eye_offset_forward = direction_vector * (SNAKE_SEGMENT_SIZE * 0.3)

eye_radius = int(SNAKE_SEGMENT_SIZE * 0.25)
pupil_radius = int(eye_radius * 0.5)
```

---

## 🍎 FOOD SYSTEM

### Core Files

- `src/core/food.py` - Food entity and management
- `src/utils/constants.py` - Food configuration

### Food Types & Effects

**Food Types** (`src/utils/constants.py`)

```python
# Food type constants
NORMAL_FOOD = 0              # Standard growth
SPEED_BOOST_FOOD = 1         # Temporary speed increase
SLOW_FOOD = 2                # Temporary speed decrease
IMMUNITY_FOOD = 3            # Protection from hunters
GROWTH_FOOD = 4              # Extra growth
SHRINK_FOOD = 5              # Size reduction

# Effect durations
SPEED_BOOST_DURATION = 5.0   # Seconds
SLOW_EFFECT_DURATION = 3.0   # Seconds
IMMUNITY_DURATION = 8.0      # Seconds

# Effect multipliers
SPEED_BOOST_MULTIPLIER = 1.5 # 50% speed increase
SLOW_EFFECT_MULTIPLIER = 0.6 # 40% speed decrease

# Growth amounts
GROWTH_FOOD_SIZE_INCREASE = 3  # Extra segments
SHRINK_FOOD_SIZE_DECREASE = 2  # Lost segments
SHRINK_FOOD_MIN_SIZE = 2       # Minimum size after shrinking
```

### Food Spawning

**Spawn Configuration** (`src/utils/constants.py`)

```python
FOOD_SIZE = 6                 # Visual size
FOOD_SPAWN_RATE = 2.0         # Seconds between spawns
MAX_FOOD_ON_SCREEN = 15       # Maximum food items
SPECIAL_FOOD_CHANCE = 0.15    # 15% chance for special food
```

### Food Effects Implementation

**Effect Application** (`src/core/snake.py`)

```python
# Speed boost effect
def _apply_speed_boost(self):
    self.effect_type = "speed_boost"
    self.effect_end_time = time.time() + SPEED_BOOST_DURATION
    self.physics_body.max_speed = SNAKE_BASE_SPEED * SPEED_BOOST_MULTIPLIER

# Slow effect
def _apply_slow_effect(self):
    self.effect_type = "slow"
    self.effect_end_time = time.time() + SLOW_EFFECT_DURATION
    self.physics_body.max_speed = SNAKE_BASE_SPEED * SLOW_EFFECT_MULTIPLIER

# Immunity effect
def _apply_immunity(self):
    self.effect_type = "immunity"
    self.effect_end_time = time.time() + IMMUNITY_DURATION
```

**Effect Clearing** (`_clear_effect()`)

```python
def _clear_effect(self):
    self.effect_type = None
    self.effect_end_time = 0
    self.physics_body.max_speed = SNAKE_BASE_SPEED

    # Adjust for hunter
    if self.is_hunter:
        self.physics_body.max_speed *= 0.9
```

---

## 🎮 CONFIGURATION PARAMETERS

### Performance Tuning

```python
# Segment following responsiveness
follow_speed = 0.98              # 0.0-1.0 (higher = more responsive)

# Path tracking optimization
max_path_length = 50             # Maximum path history
path_update_frequency = 2        # Update every N frames

# AI decision frequency
direction_change_chance = 0.15   # 15% chance per frame to change direction
```

### Balance Parameters

```python
# Hunter evolution
HUNTER_EVOLUTION_FOOD_COUNT = 6  # Food needed to become hunter
HUNTER_FEAR_MARGIN = 5           # Size advantage for hunter vs hunter
HUNTER_SIZE_GAIN_RATIO = 0.33    # Percentage of eaten snake's size gained

# Speed penalties
SIZE_SPEED_PENALTY_FACTOR = 0.05 # How much size affects speed
HUNTER_SPEED_PENALTY = 0.9       # Hunter speed multiplier
```

### Visual Parameters

```python
# Rendering
SNAKE_SEGMENT_SIZE = 8           # Segment radius
SNAKE_SEGMENT_SPACING = 8        # Distance between segments
EYE_SIZE_RATIO = 0.25           # Eye size relative to segment
PUPIL_SIZE_RATIO = 0.5          # Pupil size relative to eye
INNER_CIRCLE_OFFSET = 3         # Inner circle depth effect
```

---

## 📝 EDITING GUIDE

### Common Modifications

#### Change Snake Speed

1. **Base Speed**: Edit `SNAKE_BASE_SPEED` in `constants.py`
2. **Size Penalty**: Modify `size_penalty_factor` in `_update_speed_by_size()`
3. **Hunter Penalty**: Adjust multiplier in `_transform_to_hunter()`

#### Adjust Hunter System

1. **Evolution Requirement**: Change `HUNTER_EVOLUTION_FOOD_COUNT`
2. **Size Advantage**: Modify `HUNTER_FEAR_MARGIN`
3. **Size Gain**: Adjust `HUNTER_SIZE_GAIN_RATIO`

#### Modify Food Effects

1. **Duration**: Edit duration constants in `constants.py`
2. **Strength**: Modify multiplier constants
3. **New Effects**: Add new effect types and implement in `eat_food()`

#### Visual Customization

1. **Colors**: Edit color constants in `constants.py`
2. **Sizes**: Modify `SNAKE_SEGMENT_SIZE` and related ratios
3. **Effects**: Adjust inner circle offsets and eye positioning

### Adding New Features

#### New Food Type

1. Add constant in `constants.py`
2. Add color mapping in food system
3. Implement effect in `eat_food()` method
4. Add application method (`_apply_new_effect()`)

#### New Snake Behavior

1. Add AI logic in `_update_snake_ai()`
2. Create decision calculation method
3. Add configuration parameters
4. Test and balance

#### Visual Enhancement

1. Modify `_draw_snakes()` in `game_engine.py`
2. Add new visual elements
3. Configure appearance parameters
4. Optimize rendering performance

---

## 🔍 DEBUGGING TIPS

### Performance Issues

- Check `max_path_length` if snakes lag
- Reduce `follow_speed` for less CPU usage
- Adjust `path_update_frequency` for optimization

### Movement Problems

- Verify physics constants in `constants.py`
- Check segment spacing calculations
- Review path tracking logic

### AI Behavior Issues

- Debug decision value calculations
- Check priority logic in AI methods
- Verify distance calculations

### Visual Glitches

- Check coordinate conversion (`vector2_to_int_tuple`)
- Verify drawing order (lines before circles)
- Review color calculations

---

## 📚 KEY FILES SUMMARY

| File             | Purpose         | Key Functions                                  |
| ---------------- | --------------- | ---------------------------------------------- |
| `snake.py`       | Snake entity    | `update()`, `_update_segments()`, `eat_food()` |
| `game_engine.py` | Game logic & AI | `_update_snake_ai()`, `_draw_snakes()`         |
| `constants.py`   | Configuration   | All tuning parameters                          |
| `food.py`        | Food system     | Spawning and effect management                 |

This guide provides everything needed to modify snake and food systems effectively. Reference specific line numbers and function names when making changes.
