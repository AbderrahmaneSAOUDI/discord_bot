#!/usr/bin/env python3
"""
Discord Bot - Simplified and Clean Architecture
Entry point for the Discord bot with organized command structure.
"""

import asyncio
import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from core.bot_instance import create_bot, run_bot


def main():
    """Main entry point for the Discord bot."""
    try:
        bot = create_bot()
        run_bot(bot)
    except KeyboardInterrupt:
        print("\n*** Bot shutdown requested by user")
    except Exception as error:
        print(f"*** Fatal error starting bot: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()