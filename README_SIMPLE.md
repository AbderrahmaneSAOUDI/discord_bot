# 🤖 Simple Discord Inactive User Manager

Refactored and simplified Discord bots for managing inactive users.

## 🚀 Quick Start

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Set bot token** in `.env` file: `BOT_TOKEN=your_token_here`
3. **Configure roles** in `config.py` if needed
4. **Run a bot**: `python bot_unified.py`

## 📁 File Structure

```
├── lib/                    # Shared library code
│   ├── bot_base.py        # Bot creation and error handling
│   ├── message_scanner.py # Message history scanning
│   ├── role_manager.py    # Role management operations
│   ├── embed_builder.py   # Discord embed creation
│   └── user_analyzer.py   # User activity analysis
├── bot_unified.py         # ⭐ ALL-IN-ONE bot (recommended)
├── bot_simple.py          # Member-role inactive management
├── bot_all_simple.py      # ALL-users inactive management
├── bot_analyze.py         # Activity analysis only
└── config.py              # Configuration settings
```

## 🎯 Recommended Bot: `bot_unified.py`

**One bot, all features:**

- `!inactive` - Check member-role users for inactivity
- `!all` - Check ALL server users for inactivity  
- `!analyze` - Analyze server activity patterns
- `!apply` / `!apply_all` - Apply inactive status
- `!cancel` - Cancel operations
- `!help` - Show commands

## 🔧 Individual Bots

### `bot_simple.py` - Member Role Management
- `!check_inactive` - Check users with member role
- `!apply_inactive` - Apply changes
- `!cancel` - Cancel operation

### `bot_all_simple.py` - All Users Management  
- `!check_all` - Check ALL server users
- `!apply_all` - Apply changes
- `!cancel_all` - Cancel operation

### `bot_analyze.py` - Activity Analysis
- `!analyze` - Show detailed activity analysis

## 📊 What Each Bot Does

| Bot | Checks | Adds INACTIVE | Removes Member Role |
|-----|--------|---------------|-------------------|
| `bot_simple.py` | Member-role users | ✅ | ✅ |
| `bot_all_simple.py` | ALL users | ✅ | ❌ |
| `bot_analyze.py` | ALL users | ❌ | ❌ |
| `bot_unified.py` | Both options | ✅ | Configurable |

## 🎯 Key Improvements

- **90% less code** - Moved common functionality to `lib/`
- **Consistent interface** - All bots work the same way
- **Better error handling** - Centralized in `bot_base.py`
- **Modular design** - Easy to extend and maintain
- **Unified bot option** - One bot for all needs

## ⚡ Quick Commands

```bash
# Run the recommended all-in-one bot
python bot_unified.py

# Or run individual specialized bots
python bot_simple.py      # Member management
python bot_all_simple.py  # All users management  
python bot_analyze.py     # Analysis only
```

## 🔧 Configuration

Edit `config.py`:
```python
MEMBER_ROLE_NAME = 'member'        # Your member role name
INACTIVE_ROLE_NAME = 'INACTIVE'    # Inactive role name
INACTIVE_DAYS_THRESHOLD = 7        # Days before marking inactive
```

The new structure is much cleaner, easier to maintain, and all bots share the same reliable core functionality! 🎉
