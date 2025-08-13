# SNAIKS Project Structure

## 📁 Recommended Directory Structure

```w
SNAKES/
├── README.md                 # Main project documentation
├── requirements.txt          # Python dependencies
├── setup.py                 # Project setup configuration
├── .gitignore              # Git ignore rules
│
├── src/                    # Main source code
│   ├── __init__.py
│   ├── main.py             # Application entry point
│   │
│   ├── core/               # Core game mechanics
│   │   ├── __init__.py
│   │   ├── game_engine.py  # Main game loop and coordination
│   │   ├── snake.py        # Snake entity implementation
│   │   ├── food.py         # Food system (normal + special types)
│   │   ├── physics.py      # Movement, collision, physics
│   │   └── entities.py     # Base entity classes
│   │
│   ├── ai/                 # AI and machine learning
│   │   ├── __init__.py
│   │   ├── decision_tree.py    # ML model implementation
│   │   ├── feature_extractor.py # Extract features for ML
│   │   ├── data_collector.py   # Training data collection
│   │   ├── trainer.py          # Model training pipeline
│   │   └── ai_controller.py    # AI decision making
│   │
│   ├── effects/            # Visual and game effects
│   │   ├── __init__.py
│   │   ├── special_food.py     # Special food types implementation
│   │   ├── visual_effects.py   # Visual feedback system
│   │   ├── environment.py      # Environmental effects
│   │   └── particles.py        # Particle system
│   │
│   ├── utils/              # Utilities and helpers
│   │   ├── __init__.py
│   │   ├── config.py           # Configuration management
│   │   ├── constants.py        # Game constants
│   │   ├── logger.py           # Data logging system
│   │   ├── math_utils.py       # Mathematical utilities
│   │   └── file_manager.py     # File I/O operations
│   │
│   └── ui/                 # User interface
│       ├── __init__.py
│       ├── renderer.py         # Main rendering system
│       ├── hud.py             # HUD and statistics display
│       └── colors.py          # Color definitions
│
├── data/                   # Data files and logs
│   ├── models/             # Saved ML models
│   │   ├── decision_tree_v1.pkl
│   │   ├── decision_tree_v2.pkl
│   │   └── model_metadata.json
│   │
│   ├── training_data/      # Training datasets
│   │   ├── snake_movements.log
│   │   ├── processed/          # Cleaned training data
│   │   └── archives/           # Historical data
│   │
│   ├── logs/               # Game activity logs
│   │   ├── game_activity.log
│   │   ├── performance.log
│   │   └── error.log
│   │
│   └── config/             # Configuration files
│       ├── game_settings.json
│       ├── ai_parameters.json
│       └── visual_config.json
│
├── docs/                   # Documentation
│   ├── ROADMAP.md              # Development roadmap
│   ├── DESIGN_DECISIONS.md     # Technical decisions
│   ├── AI_FEATURES.md          # AI feature specifications
│   ├── PROJECT_STRUCTURE.md    # This file
│   │
│   ├── implementation/         # Implementation strategy docs
│   │   ├── phase1_core.md
│   │   ├── phase2_hunters.md
│   │   ├── phase3_starvation.md
│   │   └── phase4_effects.md
│   │
│   └── api/                   # Code documentation
│       ├── snake_api.md
│       ├── ai_api.md
│       └── effects_api.md
│
├── tests/                  # Test files
│   ├── __init__.py
│   ├── test_snake.py
│   ├── test_collision.py
│   ├── test_ai.py
│   └── test_effects.py
│
├── scripts/                # Utility scripts
│   ├── train_model.py          # Model training script
│   ├── analyze_data.py         # Data analysis utilities
│   ├── benchmark.py            # Performance benchmarking
│   └── cleanup_logs.py         # Log management
│
├── assets/                 # Game assets (if needed)
│   ├── images/
│   ├── sounds/
│   └── fonts/
│
└── .github/               # GitHub configuration
    └── instructions/
        └── rules.instructions.md
```

---

## 🔧 Core Module Responsibilities

### **src/core/**

- `game_engine.py`: Main game loop, entity management, timing
- `snake.py`: Snake entity, movement, growth, state management
- `food.py`: Food spawning, types, collision detection
- `physics.py`: Movement physics, collision detection, boundaries
- `entities.py`: Base classes for all game entities

### **src/ai/**

- `decision_tree.py`: Scikit-learn decision tree implementation
- `feature_extractor.py`: Convert game state to ML features
- `data_collector.py`: Log training data in real-time
- `trainer.py`: Train and validate ML models
- `ai_controller.py`: AI decision making and execution

### **src/effects/**

- `special_food.py`: Speed boost, immunity, growth, slow, shrink food
- `visual_effects.py`: Pulsing colors, particle effects, visual feedback
- `environment.py`: Black holes, speed zones, food magnets
- `particles.py`: Particle system for visual effects

### **src/utils/**

- `config.py`: Load/save configuration files
- `logger.py`: Game activity and ML data logging
- `constants.py`: Game constants (speeds, sizes, colors)
- `math_utils.py`: Vector math, distance calculations
- `file_manager.py`: File I/O, data persistence

---

## 📋 Implementation Priority

### **Phase 1: Core Foundation**

```t
src/
├── main.py
├── core/
│   ├── game_engine.py
│   ├── snake.py
│   ├── food.py
│   └── physics.py
└── utils/
    ├── config.py
    ├── constants.py
    └── logger.py
```

### **Phase 2: Basic AI**

```r
src/
└── ai/
    ├── feature_extractor.py
    ├── data_collector.py
    └── ai_controller.py (rule-based initially)
```

### **Phase 3: Starvation & Visual**

```r
src/
├── effects/
│   └── visual_effects.py
└── ui/
    ├── renderer.py
    └── colors.py
```

### **Phase 4: Special Food**

```r
src/
└── effects/
    └── special_food.py
```

### **Phase 5: Machine Learning**

```r
src/
└── ai/
    ├── decision_tree.py
    └── trainer.py

scripts/
└── train_model.py
```

---

## 🗂️ File Naming Conventions

### **Python Files**

- Use snake_case for all Python files
- Descriptive names: `feature_extractor.py` not `features.py`
- Test files: `test_[module_name].py`

### **Data Files**

- Log files: `[category]_[date].log`
- Models: `[model_type]_v[version].pkl`
- Config: `[category]_settings.json`

### **Documentation**

- Markdown files: `UPPERCASE.md` for main docs
- Implementation docs: `lowercase.md`
- API docs: `[module]_api.md`

---

## 📊 Data Flow Architecture

```r
Game Loop
    ↓
Game Engine
    ↓
Entity Updates (snakes, food)
    ↓
Feature Extraction → ML Data Logger
    ↓
AI Decision Making
    ↓
Entity Actions → Game Activity Logger
    ↓
Rendering System
```

---

## 🔒 Configuration Management

### **Configuration Files**

- `game_settings.json`: Game rules, physics constants
- `ai_parameters.json`: ML model parameters, training settings
- `visual_config.json`: Colors, effects, rendering options

### **Environment Variables**

- `SNAIKS_DEBUG`: Enable debug logging
- `SNAIKS_DATA_DIR`: Override default data directory
- `SNAIKS_LOG_LEVEL`: Set logging level

---

## 🧪 Testing Strategy

### **Unit Tests**

- Core mechanics: snake movement, collision detection
- AI components: feature extraction, decision making
- Effects: special food behavior, visual effects

### **Integration Tests**

- Multi-snake interactions
- AI training pipeline
- Data logging accuracy

### **Performance Tests**

- Frame rate with multiple snakes
- Memory usage during long sessions
- ML decision speed benchmarks

---

## 📈 Monitoring & Logging

### **Performance Monitoring**

- Frame rate tracking
- Memory usage monitoring
- AI decision time profiling

### **Game Activity Logging**

- All entity spawns/deaths
- Food consumption events
- Hunter transformations
- Starvation events

### **ML Data Logging**

- Snake decisions with full context
- Training data quality metrics
- Model performance over time

---

_This structure will evolve as the project develops, but provides a solid foundation for organized development._
