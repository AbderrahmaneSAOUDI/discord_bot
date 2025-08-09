#!/usr/bin/env python3
"""
Unified, simplified Discord bot entrypoint.
Commands:
- !inactive   → check member-role users (adds INACTIVE, removes member role on apply)
- !all        → check ALL users (adds INACTIVE only on apply)
- !analyze    → analyze activity of all users (alias: !calculate)
- !apply      → apply changes for member-role check
- !apply_all  → apply changes for all-users check
- !cancel     → cancel pending operation
- !help       → show help
"""

from discord.ext import commands
from lib.bot_base import create_bot, run_bot
from lib.user_analyzer import UserAnalyzer
from lib.embed_builder import EmbedBuilder
from config import COMMAND_CHANNEL_ID

# Create bot and analyzer
bot = create_bot()
analyzer = UserAnalyzer()
# Store pending operations per guild
bot.pending = {}

def _check_channel(ctx: commands.Context) -> bool:
    return not COMMAND_CHANNEL_ID or ctx.channel.id == COMMAND_CHANNEL_ID

@bot.command(name='inactive')
@commands.has_permissions(manage_roles=True)
async def cmd_inactive(ctx: commands.Context):
    """Check users with member role for inactivity (7+ days)."""
    if not _check_channel(ctx):
        await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
        return

    await ctx.send("🔍 Checking member-role users for inactivity…")
    inactive_users, error = await analyzer.get_inactive_users(ctx.guild, member_role_only=True)
    if error:
        await ctx.send(f"❌ {error}")
        return
    if not inactive_users:
        await ctx.send("✅ No inactive members found!")
        return

    embed = EmbedBuilder.build_inactive_list(inactive_users, remove_member_role=True)
    embed.set_footer(text="Use !apply to proceed or !cancel to abort")
    await ctx.send(embed=embed)
    bot.pending[ctx.guild.id] = ('members', inactive_users)

@bot.command(name='all')
@commands.has_permissions(manage_roles=True)
async def cmd_all(ctx: commands.Context):
    """Check ALL server users for inactivity (7+ days)."""
    if not _check_channel(ctx):
        await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
        return

    await ctx.send("🔍 Checking ALL server users for inactivity…")
    inactive_users, error = await analyzer.get_inactive_users(ctx.guild, member_role_only=False)
    if error:
        await ctx.send(f"❌ {error}")
        return
    if not inactive_users:
        await ctx.send("✅ No inactive users found!")
        return

    embed = EmbedBuilder.build_inactive_list(inactive_users, title_prefix="ALL ", remove_member_role=False)
    embed.set_footer(text="Use !apply_all to proceed or !cancel to abort")
    await ctx.send(embed=embed)
    bot.pending[ctx.guild.id] = ('all', inactive_users)

@bot.command(name='analyze', aliases=['calculate'])
@commands.has_permissions(manage_roles=True)
async def cmd_analyze(ctx: commands.Context):
    """Analyze last message activity for ALL server members."""
    if not _check_channel(ctx):
        await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
        return

    await ctx.send("📊 Analyzing server activity…")
    member_data, error = await analyzer.get_all_member_activity(ctx.guild)
    if error:
        await ctx.send(f"❌ {error}")
        return
    if not member_data:
        await ctx.send("❌ No members to analyze!")
        return

    embed = EmbedBuilder.build_activity_analysis(member_data)
    embed.set_footer(text=f"Analysis completed • {len(member_data)} total members")
    await ctx.send(embed=embed)

@bot.command(name='apply')
@commands.has_permissions(manage_roles=True)
async def cmd_apply(ctx: commands.Context):
    """Apply inactive role + remove member role (for member-role check)."""
    if ctx.guild.id not in bot.pending:
        await ctx.send("❌ Nothing to apply. Run `!inactive` first.")
        return

    operation_type, users = bot.pending[ctx.guild.id]
    if operation_type != 'members':
        await ctx.send("❌ Use `!apply_all` for ALL users operation.")
        return

    await ctx.send(f"🔄 Processing {len(users)} users…")
    results = await analyzer.apply_inactive_status(ctx.guild, users, remove_member_role=True)
    embed = EmbedBuilder.build_results(results, title="Inactive Status Applied (Members)")
    await ctx.send(embed=embed)
    del bot.pending[ctx.guild.id]

@bot.command(name='apply_all')
@commands.has_permissions(manage_roles=True)
async def cmd_apply_all(ctx: commands.Context):
    """Apply inactive role only (for ALL users check)."""
    if ctx.guild.id not in bot.pending:
        await ctx.send("❌ Nothing to apply. Run `!all` first.")
        return

    operation_type, users = bot.pending[ctx.guild.id]
    if operation_type != 'all':
        await ctx.send("❌ Use `!apply` for member-role operation.")
        return

    await ctx.send(f"🔄 Processing {len(users)} users…")
    results = await analyzer.apply_inactive_status(ctx.guild, users, remove_member_role=False)
    embed = EmbedBuilder.build_results(results, title="Inactive Status Applied (ALL Users)")
    await ctx.send(embed=embed)
    del bot.pending[ctx.guild.id]

@bot.command(name='cancel')
@commands.has_permissions(manage_roles=True)
async def cmd_cancel(ctx: commands.Context):
    """Cancel any pending operation."""
    if ctx.guild.id in bot.pending:
        del bot.pending[ctx.guild.id]
        await ctx.send("✅ Operation cancelled.")
    else:
        await ctx.send("❌ No pending operation.")

@bot.command(name='help')
async def cmd_help(ctx: commands.Context):
    """Show available commands."""
    await ctx.send(
        """
🤖 Inactive User Manager

Commands:
• `!inactive`  – Check member-role users for inactivity
• `!all`       – Check ALL users for inactivity
• `!analyze`   – Analyze activity (alias: `!calculate`)
• `!apply`     – Apply inactive to member-role users (removes member role)
• `!apply_all` – Apply inactive to ALL users (does not remove roles)
• `!cancel`    – Cancel pending operation
        """.strip()
    )

if __name__ == "__main__":
    run_bot(bot)