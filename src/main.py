#!/usr/bin/env python3
"""
SNAIKS - Snake Battle Royale AI Simulation
Main entry point for the game
"""

import pygame
import sys
import time
from core.game_engine import GameEngine
from utils.config import config
from utils.constants import *
from utils.logger import game_logger


def main():
    """Main game function"""
    try:
        # Initialize Pygame
        pygame.init()

        # Load configuration
        config.load_from_file("game_settings.json")

        # Create game engine
        game = GameEngine(
            screen_width=config.get("game", "screen_width", SCREEN_WIDTH),
            screen_height=config.get("game", "screen_height", SCREEN_HEIGHT),
            fps=config.get("game", "fps", FPS),
        )

        print("🐍 SNAIKS - Snake Battle Royale AI Simulation")
        print("=" * 50)
        print("Starting game engine...")

        # Run the game
        game.run()

    except KeyboardInterrupt:
        print("\n🛑 Game interrupted by user")
    except Exception as e:
        print(f"❌ Error running game: {e}")
        game_logger.activity_logger.error(f"GAME_ERROR,{str(e)}")
        return 1
    finally:
        # Cleanup
        game_logger.close()
        pygame.quit()
        print("🏁 Game shutdown complete")

    return 0


if __name__ == "__main__":
    sys.exit(main())
