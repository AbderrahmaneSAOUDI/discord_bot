"""
Core bot instance and setup.
Contains the main bot class and initialization logic.
"""

import discord
from discord.ext import commands
from typing import Dict, Any

from .config import BOT_TOKEN


class DiscordBot(commands.Bot):
    """
    Main Discord bot class with organized command structure.
    Handles cog loading and maintains guild-specific state.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Track pending operations per guild
        self.pending: Dict[int, Dict[str, Any]] = {}
        
    async def setup_hook(self):
        """Load all command cogs during bot startup."""
        print("Loading bot commands...")
        
        # Import and register all command cogs
        from commands.inactive import InactiveCog
        from commands.all_users import AllUsersCog  
        from commands.analyze import AnalyzeCog
        from commands.manage import ManageCog
        from commands.full_server import FullServerCog
        
        # Add cogs to the bot
        cogs = [
            ("Inactive Users", InactiveCog(self)),
            ("All Users", AllUsersCog(self)),
            ("Analysis", AnalyzeCog(self)),
            ("Management", ManageCog(self)),
            ("Full Server", FullServerCog(self))
        ]
        
        for name, cog in cogs:
            try:
                await self.add_cog(cog)
                print(f"*** Loaded {name} commands")
            except Exception as error:
                print(f"*** Failed to load {name}: {error}")
                
        print(f"*** Bot setup complete! Loaded {len(self.cogs)} command modules")

    async def on_ready(self):
        """Called when the bot has successfully connected to Discord."""
        print(f"\n*** {self.user} has connected to Discord!")
        print(f"*** Connected to {len(self.guilds)} server(s)")
        print(f"*** Serving {sum(guild.member_count for guild in self.guilds)} total users")
        print("=" * 50)

    async def on_command_error(self, ctx, error):
        """Global error handler for bot commands."""
        import aiohttp
        import socket
        
        if isinstance(error, commands.MissingPermissions):
            await self._handle_permission_error(ctx, error)
        elif isinstance(error, commands.CommandNotFound):
            # Ignore unknown commands silently
            pass
        elif isinstance(error, (aiohttp.ClientConnectorDNSError, socket.gaierror)):
            await self._handle_network_error(ctx, error)
        elif isinstance(error, commands.BotMissingPermissions):
            await self._handle_bot_permission_error(ctx, error)
        else:
            await self._handle_generic_error(ctx, error)

    async def _handle_permission_error(self, ctx, error):
        """Handle user permission errors."""
        try:
            embed = discord.Embed(
                title="❌ Permission Denied",
                description="You don't have permission to use this command.",
                color=discord.Color.red()
            )
            embed.add_field(
                name="Required Permission", 
                value="Manage Roles", 
                inline=False
            )
            await ctx.send(embed=embed)
        except Exception:
            print(f"Failed to send permission error message: {error}")

    async def _handle_network_error(self, ctx, error):
        """Handle network connectivity issues."""
        print(f"Network connectivity issue: {error}")
        print("This is likely temporary. Bot will continue running.")
        
    async def _handle_bot_permission_error(self, ctx, error):
        """Handle bot permission errors."""
        try:
            embed = discord.Embed(
                title="❌ Bot Missing Permissions",
                description="I don't have the required permissions to perform this action.",
                color=discord.Color.red()
            )
            embed.add_field(
                name="Missing Permissions",
                value=", ".join(error.missing_permissions),
                inline=False
            )
            await ctx.send(embed=embed)
        except Exception:
            print(f"Failed to send bot permission error: {error}")

    async def _handle_generic_error(self, ctx, error):
        """Handle other errors."""
        print(f"Error in command {ctx.command}: {error}")
        try:
            embed = discord.Embed(
                title="❌ Command Error",
                description=f"An error occurred while executing the command.",
                color=discord.Color.red()
            )
            embed.add_field(name="Error", value=str(error)[:1000], inline=False)
            await ctx.send(embed=embed)
        except Exception as send_error:
            print(f"Failed to send error message: {send_error}")


def create_bot() -> DiscordBot:
    """
    Create and configure the Discord bot instance.
    
    Returns:
        DiscordBot: Configured bot instance ready to run
    """
    # Set up intents
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    intents.guilds = True
    
    # Create bot instance with custom help command disabled
    bot = DiscordBot(
        command_prefix='!',
        intents=intents,
        help_command=None,
        case_insensitive=True
    )
    
    return bot


def run_bot(bot: DiscordBot) -> None:
    """
    Run the Discord bot with proper error handling.
    
    Args:
        bot: The bot instance to run
    """
    try:
        print("✅ Starting Discord bot...")
        bot.run(BOT_TOKEN)
    except discord.LoginFailure:
        print("*** Invalid bot token. Please check your .env file.")
    except Exception as error:
        print(f"*** Failed to start bot: {error}")
        raise
