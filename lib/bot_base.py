import discord
from discord.ext import commands
from typing import Dict, List, Tuple, Any
from config import BOT_TOKEN


class InactiveBot(commands.Bot):
    """Bot with a pending operations store per guild."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Track pending operations per guild: ('members'|'all', users)
        self.pending = {}

    async def setup_hook(self):
        # Import and register cogs here to avoid top-level awaits in bot.py
        from commands.inactive import InactiveCog
        from commands.all_users import AllUsersCog
        from commands.analyze import AnalyzeCog
        from commands.manage import ManageCog
        from commands.full_server import FullServerCog

        await self.add_cog(InactiveCog(self))
        await self.add_cog(AllUsersCog(self))
        await self.add_cog(AnalyzeCog(self))
        await self.add_cog(ManageCog(self))
        await self.add_cog(FullServerCog(self))

def create_bot() -> InactiveBot:
    """Create a bot instance with standard intents"""
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    intents.guilds = True
    
    bot = InactiveBot(command_prefix='!', intents=intents)
    # Ensure pending store exists on bot
    bot.pending = {}
    
    @bot.event
    async def on_ready():
        print(f'{bot.user} has connected to Discord!')
        print(f'Bot is in {len(bot.guilds)} guilds')
    
    @bot.event
    async def on_command_error(ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to use this command. Required: Manage Roles")
        elif isinstance(error, commands.CommandNotFound):
            pass  # Ignore unknown commands
        else:
            await ctx.send(f"❌ An error occurred: {error}")
            print(f"Error in command {ctx.command}: {error}")
    
    return bot

def run_bot(bot) -> None:
    """Run the bot with error handling"""
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN not found in environment variables")
        print("Please create a .env file with your bot token:")
        print("BOT_TOKEN=your_bot_token_here")
    else:
        bot.run(BOT_TOKEN)
