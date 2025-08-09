#!/usr/bin/env python3
"""
Discord bot for comprehensive member analytics CSV export
Commands: !csv - Generate detailed member analytics CSV file
"""

from discord.ext import commands
from lib.bot_base import create_bot, run_bot
from lib.csv_analyzer import CSVAnalyzer
from config import COMMAND_CHANNEL_ID
import discord
import os

# Create bot and analyzer
bot = create_bot()
csv_analyzer = CSVAnalyzer()

@bot.command(name='csv')
@commands.has_permissions(manage_roles=True)
async def generate_csv(ctx):
    """Generate comprehensive member analytics CSV file"""
    
    # Check if command is in allowed channel
    if COMMAND_CHANNEL_ID and ctx.channel.id != COMMAND_CHANNEL_ID:
        await ctx.send(f"This command can only be used in <#{COMMAND_CHANNEL_ID}>")
        return
    
    # Send initial message
    progress_msg = await ctx.send("📊 Starting comprehensive member analytics generation...")
    
    try:
        # Generate analytics data
        await progress_msg.edit(content="🔍 Analyzing all server members... This will take several minutes for large servers.")
        
        member_data = await csv_analyzer.generate_member_analytics(ctx.guild)
        
        if not member_data:
            await progress_msg.edit(content="❌ No member data to export!")
            return
        
        # Save to CSV
        await progress_msg.edit(content="💾 Generating CSV file...")
        
        # Clean guild name for filename
        guild_name = "".join(c for c in ctx.guild.name if c.isalnum() or c in (' ', '-', '_')).strip()
        guild_name = guild_name.replace(' ', '_')
        
        filename = csv_analyzer.save_to_csv(member_data, guild_name)
        
        if not filename:
            await progress_msg.edit(content="❌ Failed to generate CSV file!")
            return
        
        # Create summary embed
        embed = discord.Embed(
            title="📊 Member Analytics CSV Generated",
            description=f"Comprehensive analysis of **{len(member_data)}** server members",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="📁 File Details:",
            value=f"**Filename:** `{filename}`\n**Members Analyzed:** {len(member_data)}\n**Data Points per Member:** 30",
            inline=False
        )
        
        embed.add_field(
            name="📋 Data Includes:",
            value="""
            **Basic Info:** User ID, Username, Display Name, Account Created
            **Server Info:** Join Date, Days in Server, Roles, Premium Status
            **Activity:** Last Message, Total Messages, Active Channels
            **Patterns:** Most Active Day/Hour, Message Streaks
            **Status:** Activity Level, Current Status
            """,
            inline=False
        )
        
        embed.add_field(
            name="🔍 30 Data Columns:",
            value="""
            `user_id`, `username`, `display_name`, `discriminator`, `account_created`,
            `joined_server`, `days_in_server`, `nickname`, `is_owner`, `premium_since`,
            `roles_count`, `highest_role`, `all_roles`, `status`, `activity`,
            `last_message_date`, `days_since_last_message`, `total_messages`,
            `messages_last_7_days`, `messages_last_30_days`, `most_active_channel`,
            `most_active_channel_messages`, `channels_posted_in`, `average_messages_per_day`,
            `first_message_date`, `longest_inactive_period_days`, `most_active_day_of_week`,
            `most_active_hour`, `activity_status`, `message_streak_days`
            """,
            inline=False
        )
        
        embed.set_footer(text=f"File saved to: {filename}")
        
        # Try to send the file if it's not too large (8MB Discord limit)
        file_size = os.path.getsize(filename)
        if file_size < 8 * 1024 * 1024:  # 8MB in bytes
            with open(filename, 'rb') as f:
                discord_file = discord.File(f, filename=os.path.basename(filename))
                await progress_msg.edit(content="✅ CSV file generated successfully!", embed=embed)
                await ctx.send(file=discord_file)
        else:
            embed.add_field(
                name="⚠️ File Size Notice:",
                value=f"File is {file_size / (1024*1024):.1f}MB - too large for Discord upload.\nFile saved locally: `{filename}`",
                inline=False
            )
            await progress_msg.edit(content="✅ CSV file generated successfully!", embed=embed)
    
    except Exception as e:
        await progress_msg.edit(content=f"❌ Error generating CSV: {str(e)}")
        print(f"CSV generation error: {e}")

@bot.command(name='csv_help')
async def csv_help(ctx):
    """Show help for CSV export functionality"""
    
    embed = discord.Embed(
        title="📊 Member Analytics CSV Export",
        description="Generate comprehensive analytics for all server members",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="Commands:",
        value="`!csv` - Generate member analytics CSV file\n`!csv_help` - Show this help",
        inline=False
    )
    
    embed.add_field(
        name="📋 What's Included (30 columns):",
        value="""
        **Basic Info (5):** User details, account creation
        **Server Info (5):** Join date, roles, premium status
        **Role Info (3):** Role count, highest role, all roles
        **Status Info (2):** Online status, current activity
        **Message Analytics (15):** Comprehensive messaging patterns
        """,
        inline=False
    )
    
    embed.add_field(
        name="🔍 Message Analytics Include:",
        value="""
        • Last message date & days since
        • Total messages & recent activity (7/30 days)
        • Most active channel & message count there
        • Channels posted in & average messages per day
        • Activity patterns (day of week, hour)
        • Message streaks & activity status
        """,
        inline=False
    )
    
    embed.add_field(
        name="📁 Output:",
        value="CSV file saved to `csv/` folder with timestamp\nAutomatically uploaded if under 8MB",
        inline=False
    )
    
    embed.add_field(
        name="⚠️ Note:",
        value="Analysis takes time for large servers due to message history scanning.\nRequires 'Manage Roles' permission.",
        inline=False
    )
    
    await ctx.send(embed=embed)

@bot.command(name='csv_status')
@commands.has_permissions(manage_roles=True)
async def csv_status(ctx):
    """Show CSV export status and list generated files"""
    
    csv_dir = 'csv'
    if not os.path.exists(csv_dir):
        await ctx.send("📁 No CSV files generated yet. Use `!csv` to create your first export.")
        return
    
    csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]
    
    if not csv_files:
        await ctx.send("📁 No CSV files found in csv/ directory.")
        return
    
    # Sort by modification time (newest first)
    csv_files.sort(key=lambda f: os.path.getmtime(os.path.join(csv_dir, f)), reverse=True)
    
    embed = discord.Embed(
        title="📊 CSV Export Status",
        description=f"Found {len(csv_files)} CSV files in `csv/` directory",
        color=discord.Color.blue()
    )
    
    # Show up to 10 most recent files
    file_list = []
    for i, filename in enumerate(csv_files[:10]):
        filepath = os.path.join(csv_dir, filename)
        file_size = os.path.getsize(filepath) / 1024  # KB
        mod_time = os.path.getmtime(filepath)
        mod_date = discord.utils.format_dt(discord.utils.utcnow().replace(timestamp=mod_time), style='R')
        
        file_list.append(f"`{filename}` ({file_size:.1f}KB) - {mod_date}")
    
    embed.add_field(
        name="📁 Recent Files:",
        value="\n".join(file_list) if file_list else "No files found",
        inline=False
    )
    
    if len(csv_files) > 10:
        embed.add_field(
            name="ℹ️ Note:",
            value=f"Showing 10 most recent files. Total: {len(csv_files)} files",
            inline=False
        )
    
    await ctx.send(embed=embed)

if __name__ == "__main__":
    run_bot(bot)
