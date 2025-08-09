import os
from dotenv import load_dotenv

load_dotenv()

# Bot configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')
INACTIVE_DAYS_THRESHOLD = 30
INACTIVE_ROLE_NAME = 'INACTIVE'
MEMBER_ROLE_NAME = 'MEMBER'  # Change this to your actual member role name

# Channel where bot commands can be used (optional - set to None to allow all channels)
COMMAND_CHANNEL_ID = None  # Replace with channel ID if you want to restrict commands

# Required permissions for the bot:
# - Manage Roles
# - Read Message History
# - View Channels