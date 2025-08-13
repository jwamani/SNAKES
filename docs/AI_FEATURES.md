# SNAIKS AI Features & Data Structure

## 🎯 Simplified AI Feature Set

**Target**: ~15 core features (not 47!) for practical ML implementation

---

## 📊 Core ML Input Features (Phase 1-3)

### **Basic Navigation Features (8 features)**

```python
# Current snake state
direction_x          # Current movement direction X (-1, 0, 1)
direction_y          # Current movement direction Y (-1, 0, 1)

# Food awareness
food_distance_x      # Distance to nearest food (X axis)
food_distance_y      # Distance to nearest food (Y axis)

# Environmental awareness
wall_distance_up     # Distance to top wall
wall_distance_right  # Distance to right wall
wall_distance_down   # Distance to bottom wall
wall_distance_left   # Distance to left wall
```

### **Survival Features (4 features)**

```python
# Self-preservation
self_collision_distance  # Distance to own body collision
hunter_distance         # Distance to nearest hunter snake
hunter_vec_x           # Direction to nearest hunter (X)
hunter_vec_y           # Direction to nearest hunter (Y)
```

### **Basic Context (3 features)**

```python
# Snake status
is_hunter              # 0=normal, 1=hunter
size_advantage         # Size difference vs nearest threat
starvation_level       # Time since last food (0-10 seconds)
```

**Total Phase 1-3: 15 features**

---

## 🚀 Extended Features (Phase 4+)

### **Special Food Context (Phase 4)**

```python
special_food_nearby    # Distance to nearest special food
special_food_type      # Type of nearest special food (0-5)
active_effect          # Current effect on snake (0-5)
effect_time_remaining  # Seconds left of current effect
```

### **Environmental Effects (Phase 6)**

```python
zone_effect           # Current zone effect (speed/slow/gravity)
zone_distance         # Distance to nearest zone
threat_level          # Combined environmental danger score
```

### **Advanced Features (Phase 7+)**

```python
territory_status      # Territory ownership (future)
alliance_count        # Number of allied snakes (future)
energy_level          # Energy/stamina level (future)
```

---

## 📝 Data Logging Format

### **ML Training Data (snake_movements.log)**

```csv
# Phase 1-3 Format (15 features + action)
direction_x,direction_y,food_distance_x,food_distance_y,wall_distance_up,wall_distance_right,wall_distance_down,wall_distance_left,self_collision_distance,hunter_distance,hunter_vec_x,hunter_vec_y,is_hunter,size_advantage,starvation_level,action_taken

# Example entry:
0,0,192.0,-93.0,708.0,844.0,92.0,156.0,100.0,9999.0,0,0,0,0,2.3,RIGHT
```

### **Game Activity Log (game_activity.log)**

```
# Timestamp, Event Type, Snake ID, Details
2024-08-13 10:15:23,SPAWN,snake_001,position=(400,300) type=normal
2024-08-13 10:15:24,EAT_FOOD,snake_001,food_type=normal size_change=1
2024-08-13 10:15:45,HUNTER_TRANSFORM,snake_001,size=10 position=(450,320)
2024-08-13 10:16:02,PREDATION,snake_001,target=snake_002 size_gain=3
2024-08-13 10:16:18,DEATH,snake_002,cause=eaten_by_hunter killer=snake_001
2024-08-13 10:16:45,STARVATION_WARNING,snake_003,time_without_food=8.2
2024-08-13 10:16:50,DEATH,snake_003,cause=starvation
```

---

## 🧠 AI Decision Tree Structure

### **Phase 1-3: Basic Decision Tree**

```
IF starvation_level > 8:
    → DESPERATE_FOOD_SEEK (ignore some dangers)
ELIF is_hunter AND hunter_distance < 50 AND size_advantage > 5:
    → HUNT (pursue smaller snake)
ELIF hunter_distance < 100 AND size_advantage < -3:
    → FLEE (escape from larger hunter)
ELIF food_distance < 200:
    → SEEK_FOOD (move toward food)
ELSE:
    → EXPLORE (random safe movement)
```

### **Phase 4+: Enhanced Decision Tree**

```
IF active_effect == IMMUNITY:
    → AGGRESSIVE (can ignore hunters temporarily)
ELIF active_effect == SPEED_BOOST:
    → EXPLOIT_SPEED (hunt or escape efficiently)
ELIF special_food_nearby < 150 AND special_food_type == IMMUNITY:
    → SEEK_SPECIAL_FOOD (prioritize immunity food)
... (continue basic logic)
```

---

## 📈 Feature Addition Timeline

### **Phase 1-2: Core Features (15)**

- Basic navigation and survival
- Hunter/prey relationships
- Wall avoidance

### **Phase 3: Starvation Enhancement (16)**

- Add starvation_level feature
- Enhance survival pressure

### **Phase 4: Special Food (20)**

- Add 4 special food features
- Visual effect tracking

### **Phase 6: Environmental (23)**

- Add 3 environmental features
- Zone effects and hazards

### **Phase 7+: Advanced (30+)**

- Territory, alliance, energy systems
- Complex multi-agent behaviors

---

## 🎯 ML Model Evolution

### **Phase 1-3: Simple Decision Tree**

- 15 input features
- 4 output actions (UP, DOWN, LEFT, RIGHT)
- Basic survival strategies

### **Phase 4-5: Enhanced Decision Tree**

- 20 input features
- More complex decision rules
- Effect-aware strategies

### **Phase 6+: Advanced Models**

- 25+ input features
- Potential neural network upgrade
- Multi-objective decision making

---

## 📊 Data Collection Strategy

### **Logging Frequency**

- ML data: Every decision (30-60 times per second per snake)
- Game activity: On events only
- Performance monitoring: Every 1000 frames

### **Data Management**

- Rotate log files daily
- Compress old training data
- Keep last 7 days for training
- Archive monthly for analysis

### **Training Pipeline**

```python
# Automated training cycle
1. Collect 10,000+ decision samples
2. Preprocess and clean data
3. Train decision tree model
4. Validate on held-out data
5. Deploy if accuracy improves
6. Log performance metrics
```

---

## 🔧 Implementation Notes

### **Feature Extraction Performance**

- Cache expensive calculations (distances)
- Update features only when needed
- Use spatial partitioning for collision detection
- Batch process multiple snakes

### **Data Quality**

- Validate feature ranges
- Handle edge cases (division by zero)
- Normalize features for consistent scale
- Remove corrupted training samples

### **Model Performance**

- Target: <1ms decision time per snake
- Memory: <100MB for model storage
- Training: <30 seconds for 10k samples
- Accuracy: >80% on validation set

---

_This document will be updated as features are implemented and tested._
