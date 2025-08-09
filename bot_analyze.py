#!/usr/bin/env python3
"""
Simple Discord bot for analyzing member activity
Commands: !analyze
"""

from discord.ext import commands
from lib.bot_base import create_bot, run_bot
from lib.user_analyzer import UserAnalyzer
from lib.embed_builder import EmbedBuilder
from config import COMMAND_CHANNEL_ID

# Create bot and analyzer
bot = create_bot()
analyzer = UserAnalyzer()

@bot.command(name='analyze')
@commands.has_permissions(manage_roles=True)
async def analyze_activity(ctx):
    """Analyze last message duration for ALL server members"""
    if COMMAND_CHANNEL_ID and ctx.channel.id != COMMAND_CHANNEL_ID:
        await ctx.send(f"This command can only be used in <#{COMMAND_CHANNEL_ID}>")
        return
    
    await ctx.send("📊 Analyzing ALL server members activity...")
    
    member_data, error = await analyzer.get_all_member_activity(ctx.guild)
    if error:
        await ctx.send(f"❌ Error: {error}")
        return
    
    if not member_data:
        await ctx.send("❌ No members to analyze!")
        return
    
    embed = EmbedBuilder.build_activity_analysis(member_data)
    embed.set_footer(text=f"Analysis completed • {len(member_data)} total members")
    
    await ctx.send(embed=embed)

if __name__ == "__main__":
    run_bot(bot)
