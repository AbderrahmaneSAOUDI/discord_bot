import discord
from discord.ext import commands
from datetime import datetime, timedelta, timezone
import asyncio
from config import BOT_TOKEN, COMMAND_CHANNEL_ID

# Bot setup with intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')

class LastMessageCalculator:
    def __init__(self, bot):
        self.bot = bot
    
    async def calculate_all_last_messages(self, guild):
        """Calculate last message duration for ALL members in the server"""
        member_data = []
        current_time = datetime.now(timezone.utc)
        
        # Get ALL members in the server
        all_members = guild.members
        print(f"Calculating last message duration for ALL {len(all_members)} members...")
        
        for i, member in enumerate(all_members):
            print(f"Progress: {i+1}/{len(all_members)} members processed")
            
            if member.bot:  # Skip bots
                continue
            
            # Get last message date
            last_message_date = await self.get_last_message_date(guild, member)
            
            # Calculate duration
            if last_message_date:
                duration = current_time - last_message_date
                days = duration.days
                hours = duration.seconds // 3600
                minutes = (duration.seconds % 3600) // 60
                
                # Format duration string
                if days > 0:
                    duration_str = f"{days}d {hours}h {minutes}m"
                elif hours > 0:
                    duration_str = f"{hours}h {minutes}m"
                else:
                    duration_str = f"{minutes}m"
                
                status = "Active" if days < 7 else "Inactive"
            else:
                duration_str = "Never posted"
                status = "Never posted"
                days = float('inf')  # For sorting purposes
            
            # Get member's roles for display
            role_names = [role.name for role in member.roles if role.name != "@everyone"]
            main_role = role_names[0] if role_names else "No role"
            
            member_data.append({
                'member': member,
                'last_message_date': last_message_date,
                'duration_str': duration_str,
                'days': days if days != float('inf') else 999999,  # For sorting
                'status': status,
                'main_role': main_role,
                'all_roles': role_names
            })
        
        # Sort by days (most recent first)
        member_data.sort(key=lambda x: x['days'])
        
        print(f"Completed calculating last message duration for {len(member_data)} members")
        return member_data, None
    
    async def get_last_message_date(self, guild, member):
        """Get the date of the last message sent by a member"""
        last_message_date = None
        
        # Check all text channels the member can see
        for channel in guild.text_channels:
            if channel.permissions_for(member).read_messages:
                try:
                    # Search through recent messages (last 30 days for efficiency)
                    cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
                    async for message in channel.history(limit=1000, oldest_first=False, after=cutoff_date):
                        if message.author == member:
                            if last_message_date is None or message.created_at > last_message_date:
                                last_message_date = message.created_at
                            # Found most recent message in this channel, move to next channel
                            break
                    
                    # If no recent messages, check older messages (limited search)
                    if last_message_date is None:
                        async for message in channel.history(limit=100, oldest_first=False):
                            if message.author == member:
                                if last_message_date is None or message.created_at > last_message_date:
                                    last_message_date = message.created_at
                                break
                    
                    # Small delay to help with rate limiting
                    await asyncio.sleep(0.05)
                    
                except discord.Forbidden:
                    continue  # Skip channels we can't access
                except discord.HTTPException as e:
                    if e.status == 429:  # Rate limited
                        print(f"Rate limited on channel {channel.name}, waiting...")
                        await asyncio.sleep(1)
                        continue
                    else:
                        print(f"HTTP error checking channel {channel.name}: {e}")
                        continue
                except Exception as e:
                    print(f"Error checking channel {channel.name}: {e}")
                    continue
        
        return last_message_date

# Initialize the calculator
message_calculator = LastMessageCalculator(bot)

@bot.command(name='calculate')
@commands.has_permissions(manage_roles=True)
async def calculate_last_messages(ctx):
    """Calculate last message duration for ALL members in the server"""
    
    # Check if command is in allowed channel
    if COMMAND_CHANNEL_ID and ctx.channel.id != COMMAND_CHANNEL_ID:
        await ctx.send(f"This command can only be used in <#{COMMAND_CHANNEL_ID}>")
        return
    
    await ctx.send("📊 Calculating last message duration for ALL server members... This may take a while for large servers.")
    
    member_data, error = await message_calculator.calculate_all_last_messages(ctx.guild)
    
    if error:
        await ctx.send(f"❌ Error: {error}")
        return
    
    if not member_data:
        await ctx.send("❌ No members found to analyze!")
        return
    
    # Create statistics
    active_count = sum(1 for data in member_data if data['status'] == 'Active')
    inactive_count = sum(1 for data in member_data if data['status'] == 'Inactive')
    never_posted_count = sum(1 for data in member_data if data['status'] == 'Never posted')
    
    # Create embed with member data
    embed = discord.Embed(
        title=f"📊 Last Message Duration Analysis",
        description=f"Analysis of {len(member_data)} server members:",
        color=discord.Color.blue()
    )
    
    # Add statistics
    embed.add_field(
        name="📈 Statistics:",
        value=f"🟢 Active (< 7 days): **{active_count}**\n🟡 Inactive (7+ days): **{inactive_count}**\n🔴 Never posted: **{never_posted_count}**",
        inline=False
    )
    
    # Build member list with compact format
    member_list = []
    max_members_to_show = 50  # Show top 50 for readability
    
    for i, data in enumerate(member_data[:max_members_to_show]):
        member = data['member']
        duration_str = data['duration_str']
        main_role = data['main_role']
        status = data['status']
        
        # Truncate long names
        display_name = member.display_name[:12] + "..." if len(member.display_name) > 12 else member.display_name
        role_display = main_role[:8] + "..." if len(main_role) > 8 else main_role
        
        # Status emoji
        status_emoji = "🟢" if status == "Active" else "🟡" if status == "Inactive" else "🔴"
        
        member_list.append(f"{status_emoji} {display_name} [{role_display}] - {duration_str}")
    
    # Split into multiple fields if needed
    if member_list:
        # Split into chunks of 20 for better readability
        chunk_size = 20
        chunks = [member_list[i:i+chunk_size] for i in range(0, len(member_list), chunk_size)]
        
        for i, chunk in enumerate(chunks):
            field_text = "\n".join(chunk)
            
            # Ensure field doesn't exceed Discord's limit
            if len(field_text) > 1000:
                # Truncate if too long
                truncated_chunk = []
                char_count = 0
                for line in chunk:
                    if char_count + len(line) + 1 > 950:
                        truncated_chunk.append("... (truncated)")
                        break
                    truncated_chunk.append(line)
                    char_count += len(line) + 1
                field_text = "\n".join(truncated_chunk)
            
            start_num = i * chunk_size + 1
            end_num = min((i + 1) * chunk_size, len(member_list))
            field_name = f"📋 Members ({start_num}-{end_num}):" if len(chunks) > 1 else "📋 Most Recent Activity:"
            
            embed.add_field(
                name=field_name,
                value=field_text,
                inline=True if len(chunks) > 1 else False
            )
    
    if len(member_data) > max_members_to_show:
        embed.add_field(
            name="ℹ️ Note:",
            value=f"Showing top {max_members_to_show} members (sorted by most recent activity)\nTotal analyzed: {len(member_data)} members",
            inline=False
        )
    
    embed.add_field(
        name="🎯 Legend:",
        value="🟢 Active (< 7 days) | 🟡 Inactive (7+ days) | 🔴 Never posted\nFormat: Name [Role] - Duration",
        inline=False
    )
    
    embed.set_footer(text=f"Analysis completed • {len(member_data)} total members")
    
    try:
        await ctx.send(embed=embed)
    except discord.HTTPException as e:
        if "Must be 1024 or fewer in length" in str(e):
            # Fallback to simpler text format
            message = f"**📊 Last Message Duration Analysis**\n\n"
            message += f"**Statistics:**\n"
            message += f"🟢 Active (< 7 days): {active_count}\n"
            message += f"🟡 Inactive (7+ days): {inactive_count}\n"
            message += f"🔴 Never posted: {never_posted_count}\n\n"
            message += f"**Top 20 Members (by recent activity):**\n"
            
            for i, data in enumerate(member_data[:20]):
                member = data['member']
                duration_str = data['duration_str']
                status_emoji = "🟢" if data['status'] == "Active" else "🟡" if data['status'] == "Inactive" else "🔴"
                message += f"{i+1}. {status_emoji} {member.display_name} - {duration_str}\n"
            
            if len(member_data) > 20:
                message += f"\n... and {len(member_data) - 20} more members"
            
            await ctx.send(message)
        else:
            await ctx.send(f"❌ Error sending message: {e}")
            raise

@bot.command(name='calculate_help')
async def help_calculate(ctx):
    """Show help for last message calculation commands"""
    
    embed = discord.Embed(
        title="📊 Last Message Duration Calculator",
        description="Calculates when each member last sent a message in the server",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="Commands:",
        value="""
        `!calculate` - Calculate last message duration for ALL members
        `!calculate_help` - Show this help message
        """,
        inline=False
    )
    
    embed.add_field(
        name="What it shows:",
        value="• When each member last posted a message\n• Duration since their last message\n• Member roles and activity status\n• Server activity statistics",
        inline=False
    )
    
    embed.add_field(
        name="Status Categories:",
        value="🟢 **Active**: Posted within 7 days\n🟡 **Inactive**: Posted 7+ days ago\n🔴 **Never posted**: No messages found",
        inline=False
    )
    
    embed.add_field(
        name="Required Permissions:",
        value="• Manage Roles\n• Read Message History\n• View Channels",
        inline=False
    )
    
    embed.set_footer(text="Results are sorted by most recent activity")
    
    await ctx.send(embed=embed)

# Error handling
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You don't have permission to use this command. Required: Manage Roles")
    elif isinstance(error, commands.CommandNotFound):
        pass  # Ignore unknown commands
    else:
        await ctx.send(f"❌ An error occurred: {error}")
        print(f"Error in command {ctx.command}: {error}")

if __name__ == "__main__":
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN not found in environment variables")
        print("Please create a .env file with your bot token:")
        print("BOT_TOKEN=your_bot_token_here")
    else:
        bot.run(BOT_TOKEN)
