#!/usr/bin/env python3
"""
Simple Discord bot for checking ALL server members for inactivity
Commands: !check_all, !apply_all, !cancel_all
"""

from discord.ext import commands
from lib.bot_base import create_bot, run_bot
from lib.user_analyzer import UserAnalyzer
from lib.embed_builder import EmbedBuilder
from config import COMMAND_CHANNEL_ID

# Create bot and analyzer
bot = create_bot()
analyzer = UserAnalyzer()

@bot.command(name='check_all')
@commands.has_permissions(manage_roles=True)
async def check_all_inactive(ctx):
    """List ALL server members who are inactive (7+ days without messages)"""
    if COMMAND_CHANNEL_ID and ctx.channel.id != COMMAND_CHANNEL_ID:
        await ctx.send(f"This command can only be used in <#{COMMAND_CHANNEL_ID}>")
        return
    
    await ctx.send("🔍 Checking ALL server members for inactivity...")
    
    inactive_users, error = await analyzer.get_inactive_users(ctx.guild, member_role_only=False)
    if error:
        await ctx.send(f"❌ Error: {error}")
        return
    
    if not inactive_users:
        await ctx.send("✅ No inactive users found!")
        return
    
    embed = EmbedBuilder.build_inactive_list(inactive_users, "ALL ", remove_member_role=False)
    embed.set_footer(text="Use !apply_all to proceed or !cancel_all to abort")
    
    await ctx.send(embed=embed)
    bot.pending_all_inactive = {ctx.guild.id: inactive_users}

@bot.command(name='apply_all')
@commands.has_permissions(manage_roles=True)
async def apply_all_inactive(ctx):
    """Apply inactive status to ALL previously checked users"""
    if not hasattr(bot, 'pending_all_inactive') or ctx.guild.id not in bot.pending_all_inactive:
        await ctx.send("❌ No pending users. Run `!check_all` first.")
        return
    
    inactive_users = bot.pending_all_inactive[ctx.guild.id]
    await ctx.send(f"🔄 Processing {len(inactive_users)} users...")
    
    results = await analyzer.apply_inactive_status(ctx.guild, inactive_users, remove_member_role=False)
    embed = EmbedBuilder.build_results(results, "Inactive Status Applied (ALL Members)")
    
    await ctx.send(embed=embed)
    del bot.pending_all_inactive[ctx.guild.id]

@bot.command(name='cancel_all')
@commands.has_permissions(manage_roles=True)
async def cancel_all(ctx):
    """Cancel pending ALL operation"""
    if hasattr(bot, 'pending_all_inactive') and ctx.guild.id in bot.pending_all_inactive:
        del bot.pending_all_inactive[ctx.guild.id]
        await ctx.send("✅ ALL operation cancelled.")
    else:
        await ctx.send("❌ No pending operation.")

if __name__ == "__main__":
    run_bot(bot)
