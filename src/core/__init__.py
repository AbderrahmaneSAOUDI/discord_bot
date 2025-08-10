"""
Core bot functionality.
Contains the main bot instance and configuration.
"""

from .bot_instance import create_bot, run_bot, DiscordBot
from .config import *

__all__ = ['create_bot', 'run_bot', 'DiscordBot']
