import logging
import os
import csv
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
from .config import config


class GameLogger:
    """Handles all logging for SNAIKS game"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.logs_dir = os.path.join(data_dir, "logs")
        self.training_dir = os.path.join(data_dir, "training_data")

        # Create directories
        os.makedirs(self.logs_dir, exist_ok=True)
        os.makedirs(self.training_dir, exist_ok=True)

        # Setup activity logger
        self.setup_activity_logger()

        # Setup ML data logger
        self.setup_ml_logger()

        # Performance tracking
        self.frame_times = []
        self.last_performance_log = time.time()

    def setup_activity_logger(self):
        """Setup game activity logging"""
        log_file = os.path.join(self.logs_dir, "game_activity.log")

        # Create logger
        self.activity_logger = logging.getLogger("game_activity")
        self.activity_logger.setLevel(logging.INFO)

        # Remove existing handlers
        for handler in self.activity_logger.handlers[:]:
            self.activity_logger.removeHandler(handler)

        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)

        # Formatter
        formatter = logging.Formatter("%(asctime)s,%(levelname)s,%(message)s")
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        self.activity_logger.addHandler(file_handler)
        self.activity_logger.addHandler(console_handler)

        # Log startup
        self.activity_logger.info("GAME_START,SNAIKS game session started")

    def setup_ml_logger(self):
        """Setup ML training data logging"""
        self.ml_log_file = os.path.join(self.training_dir, "snake_movements.log")

        # Create/append to CSV file
        file_exists = os.path.exists(self.ml_log_file)
        self.ml_file = open(self.ml_log_file, "a", newline="")
        self.ml_writer = csv.writer(self.ml_file)

        # Write header if new file
        if not file_exists:
            header = [
                "direction_x",
                "direction_y",
                "food_distance_x",
                "food_distance_y",
                "wall_distance_up",
                "wall_distance_right",
                "wall_distance_down",
                "wall_distance_left",
                "self_collision_distance",
                "hunter_distance",
                "hunter_vec_x",
                "hunter_vec_y",
                "is_hunter",
                "size_advantage",
                "starvation_level",
                "action_taken",
            ]
            self.ml_writer.writerow(header)
            self.ml_file.flush()

    def log_game_event(
        self, event_type: str, snake_id: Optional[str] = None, details: str = ""
    ):
        """Log a game event"""
        message_parts = [event_type]
        if snake_id:
            message_parts.append(f"snake_id={snake_id}")
        if details:
            message_parts.append(details)

        message = ",".join(message_parts)
        self.activity_logger.info(message)

    def log_snake_spawn(self, snake_id: str, position: tuple, snake_type: str):
        """Log snake spawn event"""
        details = f"position=({position[0]:.1f},{position[1]:.1f}) type={snake_type}"
        self.log_game_event("SPAWN", snake_id, details)

    def log_food_eaten(self, snake_id: str, food_type: str, new_size: int):
        """Log food consumption event"""
        details = f"food_type={food_type} new_size={new_size}"
        self.log_game_event("EAT_FOOD", snake_id, details)

    def log_hunter_transform(self, snake_id: str, position: tuple, new_size: int):
        """Log hunter transformation event"""
        details = f"position=({position[0]:.1f},{position[1]:.1f}) size={new_size}"
        self.log_game_event("HUNTER_TRANSFORM", snake_id, details)

    def log_predation(self, hunter_id: str, prey_id: str, size_gain: int):
        """Log predation event"""
        details = f"target={prey_id} size_gain={size_gain}"
        self.log_game_event("PREDATION", hunter_id, details)

    def log_death(self, snake_id: str, cause: str, killer_id: Optional[str] = None):
        """Log snake death event"""
        details = f"cause={cause}"
        if killer_id:
            details += f" killer={killer_id}"
        self.log_game_event("DEATH", snake_id, details)

    def log_starvation_warning(self, snake_id: str, time_without_food: float):
        """Log starvation warning"""
        details = f"time_without_food={time_without_food:.1f}"
        self.log_game_event("STARVATION_WARNING", snake_id, details)

    def log_ml_decision(self, features: List[float], action: str):
        """Log ML training data"""
        if len(features) != 15:
            self.activity_logger.warning(
                f"ML_DATA_ERROR,Invalid feature count: {len(features)}, expected 15"
            )
            return

        # Append action to features
        row = features + [action]
        self.ml_writer.writerow(row)

        # Flush periodically for performance
        if hasattr(self, "_ml_write_count"):
            self._ml_write_count += 1
        else:
            self._ml_write_count = 1

        if self._ml_write_count % 100 == 0:  # Flush every 100 writes
            self.ml_file.flush()

    def log_performance(self, frame_time: float, entity_count: int):
        """Log performance metrics"""
        self.frame_times.append(frame_time)

        # Keep only last 60 frames
        if len(self.frame_times) > 60:
            self.frame_times.pop(0)

        # Log performance summary every 10 seconds
        current_time = time.time()
        if current_time - self.last_performance_log >= 10.0:
            avg_frame_time = sum(self.frame_times) / len(self.frame_times)
            avg_fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0

            details = f"avg_fps={avg_fps:.1f} entities={entity_count} frame_time={avg_frame_time*1000:.2f}ms"
            self.log_game_event("PERFORMANCE", details=details)

            self.last_performance_log = current_time

            # Warning if performance is poor
            if avg_fps < 50:
                self.activity_logger.warning(
                    f"PERFORMANCE_WARNING,Low FPS detected: {avg_fps:.1f}"
                )

    def close(self):
        """Close all log files"""
        self.log_game_event("GAME_END", details="SNAIKS game session ended")

        if hasattr(self, "ml_file"):
            self.ml_file.close()

        # Close activity logger handlers
        for handler in self.activity_logger.handlers[:]:
            handler.close()
            self.activity_logger.removeHandler(handler)


# Global logger instance
game_logger = GameLogger()
