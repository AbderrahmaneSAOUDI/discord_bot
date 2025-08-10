#!/usr/bin/env python3
"""
Unified, simplified Discord bot entrypoint.
Commands are implemented as Cogs under the commands/ package.
"""

from lib.bot_base import create_bot, run_bot

# Create bot; cogs are registered in lib.bot_base.InactiveBot.setup_hook()
bot = create_bot()

if __name__ == "__main__":
    run_bot(bot)