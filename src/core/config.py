"""
Configuration settings for the Discord bot.
Loads environment variables and defines bot constants.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Bot Token (Required)
BOT_TOKEN = os.getenv('BOT_TOKEN')

# Role Management Settings
INACTIVE_DAYS_THRESHOLD = int(os.getenv('INACTIVE_DAYS_THRESHOLD', '30'))
INACTIVE_ROLE_NAME = os.getenv('INACTIVE_ROLE_NAME', 'INACTIVE')
MEMBER_ROLE_NAME = os.getenv('MEMBER_ROLE_NAME', 'MEMBER')

# Channel Restrictions (Optional)
COMMAND_CHANNEL_ID = os.getenv('COMMAND_CHANNEL_ID')
if COMMAND_CHANNEL_ID:
    try:
        COMMAND_CHANNEL_ID = int(COMMAND_CHANNEL_ID)
    except ValueError:
        COMMAND_CHANNEL_ID = None

# Bot Permissions Required:
# - Manage Roles
# - Read Message History  
# - View Channels
# - Send Messages
# - Use Slash Commands

# Validation
if not BOT_TOKEN:
    raise ValueError(
        "BOT_TOKEN not found in environment variables. "
        "Please create a .env file with your bot token: BOT_TOKEN=your_token_here"
    )
