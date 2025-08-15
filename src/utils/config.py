import json
import os
from typing import Dict, Any


class Config:
    """Configuration manager for SNAIKS game settings"""

    def __init__(self, config_dir: str = "data/config"):
        self.config_dir = config_dir
        self.settings = {}
        self.load_default_settings()

    def load_default_settings(self):
        """Load default game settings"""
        self.settings = {
            "game": {
                "fps": 60,
                "screen_width": 1200,
                "screen_height": 800,
                "initial_snakes": 1,
                "max_snakes": 20,
            },
            "physics": {
                "timestep": 1 / 120,
                "gravity_strength": 50,
                "collision_tolerance": 2,
            },
            "ai": {
                "decision_frequency": 10,  # decisions per second
                "exploration_rate": 0.1,
                "training_data_buffer": 10000,
            },
            "logging": {
                "log_level": "INFO",
                "max_log_files": 7,
                "ml_data_frequency": 1,  # log every decision
            },
            "visual": {
                "show_debug_info": True,
                "particle_effects": True,
                "smooth_animation": True,
            },
        }

    def load_from_file(self, filename: str):
        """Load settings from JSON file"""
        filepath = os.path.join(self.config_dir, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, "r") as f:
                    loaded_settings = json.load(f)
                    self.settings.update(loaded_settings)
                print(f"Loaded configuration from {filepath}")
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading config from {filepath}: {e}")
        else:
            print(f"Config file {filepath} not found, using defaults")

    def save_to_file(self, filename: str):
        """Save current settings to JSON file"""
        os.makedirs(self.config_dir, exist_ok=True)
        filepath = os.path.join(self.config_dir, filename)
        try:
            with open(filepath, "w") as f:
                json.dump(self.settings, f, indent=4)
            print(f"Saved configuration to {filepath}")
        except IOError as e:
            print(f"Error saving config to {filepath}: {e}")

    def get(self, category: str, key: str, default=None):
        """Get a configuration value"""
        return self.settings.get(category, {}).get(key, default)

    def set(self, category: str, key: str, value: Any):
        """Set a configuration value"""
        if category not in self.settings:
            self.settings[category] = {}
        self.settings[category][key] = value

    def get_category(self, category: str) -> Dict[str, Any]:
        """Get all settings for a category"""
        return self.settings.get(category, {})


# Global configuration instance
config = Config()
