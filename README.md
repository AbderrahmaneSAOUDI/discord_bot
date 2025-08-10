# <span style="color:#4285F4;">Discord Bot - Simplified & Clean Architecture</span>

A modern Discord bot for managing inactive users with organized command structure and comprehensive server analysis tools.

## <span style="color:#EA4335;">🚀 Features</span>

- **Inactive User Management**: Automatically detect and manage users inactive for configurable days
- **Role Management**: Add/remove roles based on user activity
- **Server Analysis**: Comprehensive member activity analysis and reporting
- **CSV Export**: Export user data and analysis to CSV files
- **Permission System**: Role-based command access control
- **Error Handling**: Robust error handling with user-friendly messages

## <span style="color:#FBBC05;">📁 Project Structure</span>

```
_______________________________________________________________________________
|                                   |                                         |
|  discord_bot/                     |                                         |
|  ├── bot.py                       |  Main entry point                       |
|  ├── src/                         |  Source code directory                  |
|  │   ├── core/                    |  Core bot functionality                 |
|  │   │   ├── __init__.py          |                                         |
|  │   │   ├── bot_instance.py      |  Main bot class and setup               |
|  │   │   └── config.py            |  Configuration management               |
|  │   ├── commands/                |  Bot commands (Cogs)                    |
|  │   │   ├── __init__.py          |                                         |
|  │   │   ├── inactive.py          |  Inactive user management               |
|  │   │   ├── all_users.py         |  All users analysis                     |
|  │   │   ├── analyze.py           |  Activity analysis                      |
|  │   │   ├── manage.py            |  Bot management commands                |
|  │   │   └── full_server.py       |  Full server operations                 |
|  │   └── utils/                   |  Utility modules                        |
|  │       ├── __init__.py          |                                         |
|  │       ├── user_analyzer.py     |  User activity analysis                 |
|  │       ├── message_scanner.py   |  Message scanning logic                 |
|  │       ├── role_manager.py      |  Role management utilities              |
|  │       ├── embed_builder.py     |  Discord embed builder                  |
|  │       └── csv_analyzer.py      |  CSV export functionality               |
|  ├── csv/                         |  CSV export directory                   |
|  ├── requirements.txt             |  Python dependencies                    |
|  ├── .env.example                 |  Environment configuration template     |
|  └── setup.bat                    |  Windows setup script                   |
|___________________________________|_________________________________________|

```

## <span style="color:#34A853;">🛠️ Setup Instructions</span>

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

### 4. Installation

#### Option A: Automatic Setup (Windows)
```bash
#  Run the setup script
setup.bat
```

#### Option B: Manual Setup
```bash
#  Install dependencies
pip install -r requirements.txt

#  Copy environment template
cp .env.example .env

#  Edit .env file with your bot token
#  BOT_TOKEN=your_bot_token_here
```

### 5. Run the Bot
```bash
python bot.py
```

## <span style="color:#4285F4;">⚙️ Configuration</span>

Edit the `.env` file to customize bot behavior:

```env
#  Required
BOT_TOKEN=your_bot_token_here

#  Optional settings
INACTIVE_DAYS_THRESHOLD=30          #  Days before considering user inactive
INACTIVE_ROLE_NAME=INACTIVE         #  Name of inactive role
MEMBER_ROLE_NAME=MEMBER             #  Name of member role
COMMAND_CHANNEL_ID=                 #  Restrict commands to specific channel (optional)
```

## <span style="color:#EA4335;">🎮 Commands</span>

### Inactive User Management
- `!inactive` - Find and manage inactive users
- `!confirm` - Confirm pending operations
- `!cancel` - Cancel pending operations

### Analysis Commands
- `!all_users` - Analyze all server members
- `!analyze` - Detailed activity analysis with filters
- `!full_server` - Complete server analysis with CSV export

### Management Commands
- `!help` - Show all available commands
- Custom help system with detailed command descriptions

## <span style="color:#FBBC05;">🏗️ Architecture</span>

### Core Components
- **DiscordBot**: Main bot class with event handling and cog management
- **Configuration**: Centralized config management with environment variables
- **Command Cogs**: Modular command organization using discord.py cogs

### Utilities
- **UserAnalyzer**: Analyzes user activity patterns
- **MessageScanner**: Scans messages across channels for activity detection
- **RoleManager**: Handles role assignment and removal
- **EmbedBuilder**: Creates rich Discord embeds for responses
- **CSVAnalyzer**: Exports data to CSV format

### Design Patterns
- **Cog System**: Commands organized into logical groups
- **Dependency Injection**: Clean separation of concerns
- **Error Handling**: Comprehensive error handling with user feedback
- **Configuration**: Environment-based configuration management

## <span style="color:#34A853;">🔧 Development</span>

### Adding New Commands
1. Create a new cog in `src/commands/`
2. Register the cog in `src/core/bot_instance.py`
3. Follow the existing pattern for error handling and permissions

### Adding New Utilities
1. Create utility classes in `src/utils/`
2. Add imports to `src/utils/__init__.py`
3. Use dependency injection for core services

## <span style="color:#4285F4;">📝 License</span>

This project is open source and available under the MIT License.

## <span style="color:#EA4335;">🤝 Contributing</span>

1. Fork the repository
2. Create a feature branch
3. Make your changes following the existing code style
4. Test your changes
5. Submit a pull request

## <span style="color:#FBBC05;">🐛 Troubleshooting</span>

### Common Issues
- **Import Errors**: Ensure you're running from the project root directory
- **Permission Errors**: Check bot permissions in Discord server settings
- **Token Issues**: Verify your bot token in the `.env` file
- **Module Not Found**: Run `pip install -r requirements.txt`

### Getting Help
- Check the console output for detailed error messages
- Verify all environment variables are set correctly
- Ensure the bot has proper permissions in your Discord server