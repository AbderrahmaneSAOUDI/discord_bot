import discord
from discord.ext import commands
from config import BOT_TOKEN

def create_bot():
    """Create a bot instance with standard intents"""
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    intents.guilds = True
    
    bot = commands.Bot(command_prefix='!', intents=intents)
    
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

def run_bot(bot):
    """Run the bot with error handling"""
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN not found in environment variables")
        print("Please create a .env file with your bot token:")
        print("BOT_TOKEN=your_bot_token_here")
    else:
        bot.run(BOT_TOKEN)
