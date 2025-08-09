#!/usr/bin/env python3
"""
Simple Discord bot for managing inactive users with member role
Commands: !check_inactive, !apply_inactive, !cancel
"""

from discord.ext import commands
from lib.bot_base import create_bot, run_bot
from lib.user_analyzer import UserAnalyzer
from lib.embed_builder import EmbedBuilder
from config import COMMAND_CHANNEL_ID

# Create bot and analyzer
bot = create_bot()
analyzer = UserAnalyzer()

@bot.command(name='check_inactive')
@commands.has_permissions(manage_roles=True)
async def check_inactive(ctx):
    """List users with member role who are inactive (7+ days without messages)"""
    if COMMAND_CHANNEL_ID and ctx.channel.id != COMMAND_CHANNEL_ID:
        await ctx.send(f"This command can only be used in <#{COMMAND_CHANNEL_ID}>")
        return
    
    await ctx.send("🔍 Checking for inactive users...")
    
    inactive_users, error = await analyzer.get_inactive_users(ctx.guild, member_role_only=True)
    if error:
        await ctx.send(f"❌ Error: {error}")
        return
    
    if not inactive_users:
        await ctx.send("✅ No inactive users found!")
        return
    
    embed = EmbedBuilder.build_inactive_list(inactive_users, remove_member_role=True)
    embed.set_footer(text="Use !apply_inactive to proceed or !cancel to abort")
    
    await ctx.send(embed=embed)
    bot.pending_inactive = {ctx.guild.id: inactive_users}

@bot.command(name='apply_inactive')
@commands.has_permissions(manage_roles=True)
async def apply_inactive(ctx):
    """Apply inactive status to previously checked users"""
    if not hasattr(bot, 'pending_inactive') or ctx.guild.id not in bot.pending_inactive:
        await ctx.send("❌ No pending users. Run `!check_inactive` first.")
        return
    
    inactive_users = bot.pending_inactive[ctx.guild.id]
    await ctx.send(f"🔄 Processing {len(inactive_users)} users...")
    
    results = await analyzer.apply_inactive_status(ctx.guild, inactive_users, remove_member_role=True)
    embed = EmbedBuilder.build_results(results, "Inactive Status Applied")
    
    await ctx.send(embed=embed)
    del bot.pending_inactive[ctx.guild.id]

@bot.command(name='cancel')
@commands.has_permissions(manage_roles=True)
async def cancel(ctx):
    """Cancel pending operation"""
    if hasattr(bot, 'pending_inactive') and ctx.guild.id in bot.pending_inactive:
        del bot.pending_inactive[ctx.guild.id]
        await ctx.send("✅ Operation cancelled.")
    else:
        await ctx.send("❌ No pending operation.")

if __name__ == "__main__":
    run_bot(bot)
