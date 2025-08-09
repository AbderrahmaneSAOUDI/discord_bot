# Discord Inactive User Management Bot

A Discord bot that automatically manages inactive users by adding an "INACTIVE" role and removing the "member" role for users who haven't sent messages in 7+ days.

## Features

- ✅ Detects users who haven't sent messages in 7+ days
- ✅ Lists affected users before applying changes
- ✅ Requires manual confirmation before making changes
- ✅ Adds "INACTIVE" role and removes "member" role
- ✅ Comprehensive error handling and logging
- ✅ Permission-based command access

## Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher
- A Discord application/bot token

### 2. Create Discord Bot
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to "Bot" section and create a bot
4. Copy the bot token
5. Enable the following **Privileged Gateway Intents**:
   - Message Content Intent
   - Server Members Intent

### 3. Bot Permissions
Invite the bot to your server with these permissions:
- Manage Roles
- Read Message History
- View Channels
- Send Messages
- Use Slash Commands

**Important**: Make sure the bot's role is positioned above the roles it needs to manage!

### 4. Installation

1. Clone or download this project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project directory:
```env
BOT_TOKEN=your_bot_token_here
```

4. (Optional) Configure settings in `config.py`:
   - `MEMBER_ROLE_NAME`: Name of your member role (default: "member")
   - `INACTIVE_ROLE_NAME`: Name of inactive role (default: "INACTIVE")
   - `INACTIVE_DAYS_THRESHOLD`: Days before marking inactive (default: 7)
   - `COMMAND_CHANNEL_ID`: Restrict commands to specific channel (optional)

### 5. Run the Bot
```bash
python bot.py
```

## Commands

All commands require "Manage Roles" permission:

- `!check_inactive` - Lists users who would be marked as inactive
- `!apply_inactive` - Applies inactive status to previously checked users
- `!cancel` - Cancels pending inactive operation
- `!help_inactive` - Shows help information

## Usage Workflow

1. Run `!check_inactive` to see which users would be affected
2. Review the list of inactive users
3. Run `!apply_inactive` to proceed, or `!cancel` to abort
4. Users will have "INACTIVE" role added and "member" role removed

## Important Notes

- **Manual Re-activation**: Users must justify their absence in-person before being re-added to the server
- **Bot Limitations**: The bot scans message history, which may take time for large servers
- **Role Hierarchy**: Ensure the bot's role is above the roles it manages
- **Permissions**: Bot needs "Manage Roles" and "Read Message History" permissions

## Configuration

Edit `config.py` to customize:

```python
INACTIVE_DAYS_THRESHOLD = 7  # Days before marking inactive
INACTIVE_ROLE_NAME = 'INACTIVE'  # Name of inactive role
MEMBER_ROLE_NAME = 'member'  # Name of member role to remove
COMMAND_CHANNEL_ID = None  # Restrict commands to specific channel
```

## Error Handling

The bot includes comprehensive error handling:
- Missing permissions
- Role hierarchy issues
- Network timeouts
- Invalid configurations

## Security

- Commands are restricted to users with "Manage Roles" permission
- Optional channel restriction for commands
- Confirmation required before applying changes
- Detailed logging of all actions

## Support

If you encounter issues:
1. Check bot permissions and role hierarchy
2. Verify the role names in `config.py` match your server
3. Ensure the bot token is correct in `.env`
4. Check console output for error messages

## License

This project is open source and available under the MIT License.