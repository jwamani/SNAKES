# Snake Movement & Behavior Analysis

## Overview
This document explains the snake movement system, turning behavior, and why segment visibility depends on movement magnitude.

---

## Movement System Breakdown

### 1. **Direction Calculation** (`calculation_behaviour_vector`)

The snake's final direction is a **weighted combination** of multiple behaviors:

```
Final Direction = (Food Seeking × 1.5) + (Wall Avoidance × 1.0) + (Random Wander × 0.5)
```

**Behavior Priorities:**
1. **Food Seeking** (weight 1.5) - Strongest attraction when food exists
2. **Wall Avoidance** (weight 1.0) - Moderate force to avoid edges
3. **Random Wandering** (weight 0.5) - Weak exploration, only activates when no strong goal

**After combining, the vector is normalized to magnitude 1.0** for consistent movement speed.

---

## Why Segment Visibility Depends on Movement

### **Without Random Movement (Old Code):**
```python
final_direction = Vector2(0,0)  # Starts at zero
wall_avoidance = calculate_wall_avoidance(snake)  # Usually Vector2(0,0) unless near wall
final_direction += wall_avoidance * 1.0  # Still (0,0) most of time
# Result: direction = (0,0) → NO MOVEMENT
```

**Outcome:**
- Snake velocity stays at 0 or very low
- All body segments remain at nearly the same position
- Visually appears as 1-2 overlapping circles instead of a chain of segments

### **With Random Movement (Current Code):**
```python
final_direction = Vector2(0,0)
if nearest_food:
    final_direction += food_seeking * 1.5  # Strong direction when food exists
    
wall_avoidance = calculate_wall_avoidance(snake)
final_direction += wall_avoidance * 1.0

if final_direction.length_squared() < 0.1:  # Only if no strong direction
    final_direction += random_wander * 0.5  # Provides baseline movement
    
final_direction.normalize_ip()  # Makes it length 1.0
```

**Outcome:**
- Snake always has some direction (magnitude 1.0 after normalization)
- Velocity builds up through acceleration (BASE_ACCELERATION = 0.5)
- Head moves far enough each frame that segments spread out visibly
- With SNAKE_SEGMENT_RADIUS = 8 and spacing of ~8 pixels, segments form a visible chain

---

## Magnitude Analysis

### Random Movement Magnitudes:

**Case 1: Snake Already Moving**
```python
current_dir = snake.velocity.normalize()  # magnitude = 1.0
random_offset = Vector2(random(-0.8, 0.8), random(-0.8, 0.8))  # magnitude = 0 to ~1.13
result = current_dir + random_offset  # magnitude = ~0.2 to ~2.13
```
- **Min magnitude**: ~0.2 (when offset opposes direction)
- **Max magnitude**: ~2.13 (when offset aligns with direction)
- **Average**: ~1.3

**Case 2: Snake Stationary**
```python
result = Vector2(random(-1, 1), random(-1, 1))
```
- **Min magnitude**: 0 (rare, both components near 0)
- **Max magnitude**: √2 ≈ 1.41 (when both at ±1)
- **Average**: ~0.9

**After Normalization (line 65):**
All directions become **magnitude = 1.0** for consistent speed.

---

## Turning Behavior

### Current Settings (Increased from 0.3 to 0.8):

```python
random_offset = Vector2(random(-0.8, 0.8), random(-0.8, 0.8))
```

**Effect:**
- **0.3 offset** → Subtle drifting, very smooth paths
- **0.8 offset** → More pronounced turning, easier to observe direction changes
- **Larger offset** → Helps analyze movement patterns in logs

### Turning Mechanics:

1. Snake has current velocity direction (e.g., moving right: `(1, 0)`)
2. Random offset adds perpendicular component (e.g., `(0.5, 0.6)`)
3. Combined: `(1, 0) + (0.5, 0.6) = (1.5, 0.6)`
4. Normalized: `(0.93, 0.37)` → Snake now moves right-and-slightly-up
5. Over multiple frames, this creates **smooth curved paths** instead of straight lines

---

## Performance Impact

### Acceleration-Based Movement:
```python
# In snake.move() method:
desired_velocity = direction * current_max_speed
steering = desired_velocity - self.velocity
steering = steering.normalize() * self.acceleration_rate  # 0.5 pixels/frame²
self.velocity += steering
```

**Key Point**: With `BASE_ACCELERATION = 0.5`, snakes take ~10 frames to reach full speed.

- **Low acceleration** → Smooth, realistic movement but requires consistent direction
- **Zero direction** → Velocity decays, snake becomes stationary, segments bunch up

---

## Recommendations for Movement Analysis

### To Make Turning More Visible:
1. **Increase random offset** to 1.0-1.5 for sharper turns
2. **Increase BASE_ACCELERATION** to 2.0 for faster response
3. **Add periodic direction changes** every N frames

### For Logging Movement Data:
Log these values per frame:
- `snake.head_position` (x, y coordinates)
- `snake.velocity` (velocity vector)
- `direction` (final calculated direction)
- `nearest_food.position` (if exists)
- `behavior_weights` (food seeking, wall avoidance, random)

### Example Log Format (CSV):
```csv
timestamp,snake_id,pos_x,pos_y,vel_x,vel_y,dir_x,dir_y,has_food,food_dist,segment_count
0.016,abc123,400.5,300.2,3.2,1.1,0.95,0.31,True,150.3,6
```

---

## Summary

**Why segments weren't visible:**
- Direction was Vector2(0,0) most of the time
- No movement → segments overlapped → looked like 1 segment

**Why random movement fixes it:**
- Provides baseline direction when no food/walls nearby
- Snake always moves → segments spread out → visible chain

**Magnitude contribution:**
- Random movement: 0.5-1.4 before normalization
- After combining all behaviors and normalizing: Always 1.0
- Actual speed determined by acceleration buildup over time

**Current turning behavior:**
- Offset of ±0.8 creates moderate turning
- Increase to ±1.2 or ±1.5 for more dramatic curves
- Useful for analyzing pathfinding and decision-making patterns

