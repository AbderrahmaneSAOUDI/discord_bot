#!/usr/bin/env python3
"""
Unified Discord bot for inactive user management and activity analysis
Commands: 
- !inactive (check member-role users)
- !all (check all users) 
- !analyze (activity analysis)
- !apply / !apply_all (apply changes)
- !cancel / !cancel_all (cancel operations)
"""

from discord.ext import commands
from lib.bot_base import create_bot, run_bot
from lib.user_analyzer import UserAnalyzer
from lib.embed_builder import EmbedBuilder
from config import COMMAND_CHANNEL_ID

# Create bot and analyzer
bot = create_bot()
analyzer = UserAnalyzer()

def check_channel(ctx):
    """Check if command is in allowed channel"""
    return not COMMAND_CHANNEL_ID or ctx.channel.id == COMMAND_CHANNEL_ID

@bot.command(name='inactive')
@commands.has_permissions(manage_roles=True)
async def check_inactive_members(ctx):
    """Check users with member role for inactivity"""
    if not check_channel(ctx):
        await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
        return
    
    await ctx.send("🔍 Checking member-role users...")
    inactive_users, error = await analyzer.get_inactive_users(ctx.guild, True)
    
    if error:
        return await ctx.send(f"❌ {error}")
    if not inactive_users:
        return await ctx.send("✅ No inactive members!")
    
    embed = EmbedBuilder.build_inactive_list(inactive_users, remove_member_role=True)
    embed.set_footer(text="!apply to proceed, !cancel to abort")
    await ctx.send(embed=embed)
    bot.pending = {ctx.guild.id: ('members', inactive_users)}

@bot.command(name='all')
@commands.has_permissions(manage_roles=True)
async def check_all_users(ctx):
    """Check ALL server users for inactivity"""
    if not check_channel(ctx):
        await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
        return
    
    await ctx.send("🔍 Checking ALL server users...")
    inactive_users, error = await analyzer.get_inactive_users(ctx.guild, False)
    
    if error:
        return await ctx.send(f"❌ {error}")
    if not inactive_users:
        return await ctx.send("✅ No inactive users!")
    
    embed = EmbedBuilder.build_inactive_list(inactive_users, "ALL ", remove_member_role=False)
    embed.set_footer(text="!apply_all to proceed, !cancel_all to abort")
    await ctx.send(embed=embed)
    bot.pending = {ctx.guild.id: ('all', inactive_users)}

@bot.command(name='analyze')
@commands.has_permissions(manage_roles=True)
async def analyze_activity(ctx):
    """Analyze activity of ALL server members"""
    if not check_channel(ctx):
        await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
        return
    
    await ctx.send("📊 Analyzing server activity...")
    member_data, error = await analyzer.get_all_member_activity(ctx.guild)
    
    if error:
        return await ctx.send(f"❌ {error}")
    if not member_data:
        return await ctx.send("❌ No data!")
    
    embed = EmbedBuilder.build_activity_analysis(member_data)
    await ctx.send(embed=embed)

@bot.command(name='apply')
@commands.has_permissions(manage_roles=True)
async def apply_changes(ctx):
    """Apply inactive status (for member-role users)"""
    if not hasattr(bot, 'pending') or ctx.guild.id not in bot.pending:
        return await ctx.send("❌ Nothing to apply. Use !inactive first.")
    
    operation_type, users = bot.pending[ctx.guild.id]
    if operation_type != 'members':
        return await ctx.send("❌ Use !apply_all for ALL users operation.")
    
    await ctx.send(f"🔄 Processing {len(users)} users...")
    results = await analyzer.apply_inactive_status(ctx.guild, users, True)
    embed = EmbedBuilder.build_results(results, "Applied to Members")
    await ctx.send(embed=embed)
    del bot.pending[ctx.guild.id]

@bot.command(name='apply_all')
@commands.has_permissions(manage_roles=True)
async def apply_all_changes(ctx):
    """Apply inactive status (for ALL users)"""
    if not hasattr(bot, 'pending') or ctx.guild.id not in bot.pending:
        return await ctx.send("❌ Nothing to apply. Use !all first.")
    
    operation_type, users = bot.pending[ctx.guild.id]
    if operation_type != 'all':
        return await ctx.send("❌ Use !apply for member-only operation.")
    
    await ctx.send(f"🔄 Processing {len(users)} users...")
    results = await analyzer.apply_inactive_status(ctx.guild, users, False)
    embed = EmbedBuilder.build_results(results, "Applied to ALL")
    await ctx.send(embed=embed)
    del bot.pending[ctx.guild.id]

@bot.command(name='cancel')
@commands.has_permissions(manage_roles=True)
async def cancel_operation(ctx):
    """Cancel any pending operation"""
    if hasattr(bot, 'pending') and ctx.guild.id in bot.pending:
        del bot.pending[ctx.guild.id]
        await ctx.send("✅ Cancelled.")
    else:
        await ctx.send("❌ Nothing to cancel.")

# Aliases for convenience
bot.add_command(commands.Command(cancel_operation.callback, name='cancel_all'))

@bot.command(name='help')
async def show_help(ctx):
    """Show available commands"""
    embed = EmbedBuilder.build_activity_analysis([])  # Empty for template
    embed.title = "🤖 Inactive User Manager"
    embed.description = "Manage inactive users in your server"
    embed.clear_fields()
    
    embed.add_field(
        name="📋 Commands:",
        value="""
        `!inactive` - Check member-role users
        `!all` - Check ALL server users  
        `!analyze` - Analyze server activity
        `!apply` / `!apply_all` - Apply changes
        `!cancel` - Cancel operation
        """,
        inline=False
    )
    
    embed.add_field(
        name="🔄 Workflow:",
        value="1. Use `!inactive` or `!all` to check\n2. Review the list\n3. Use `!apply` or `!apply_all` to confirm\n4. Or `!cancel` to abort",
        inline=False
    )
    
    await ctx.send(embed=embed)

if __name__ == "__main__":
    run_bot(bot)
