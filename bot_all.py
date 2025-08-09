import discord
from discord.ext import commands
from datetime import datetime, timedelta, timezone
import asyncio
from config import BOT_TOKEN, INACTIVE_DAYS_THRESHOLD, INACTIVE_ROLE_NAME, MEMBER_ROLE_NAME, COMMAND_CHANNEL_ID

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

class AllMembersInactiveManager:
	def __init__(self, bot):
		self.bot = bot
	
	async def get_all_inactive_users(self, guild):
		"""Get list of ALL users (regardless of roles) who haven't sent messages in INACTIVE_DAYS_THRESHOLD days"""
		inactive_users = []
		cutoff_date = datetime.now(timezone.utc) - timedelta(days=INACTIVE_DAYS_THRESHOLD)
		
		# Get inactive role to skip users who already have it
		inactive_role = discord.utils.get(guild.roles, name=INACTIVE_ROLE_NAME)
		
		# Get ALL members in the server
		all_members = guild.members
		print(f"Checking ALL {len(all_members)} members in server for inactivity...")
		
		for i, member in enumerate(all_members):
			print(f"Progress: {i+1}/{len(all_members)} members checked")
			
			if member.bot:  # Skip bots
				continue
				
			# Skip if already has inactive role
			if inactive_role and inactive_role in member.roles:
				continue
			
			# Check last message across all channels
			last_message_date = await self.get_last_message_date(guild, member)
			
			if last_message_date is None or last_message_date < cutoff_date:
				# Get member's roles for display
				role_names = [role.name for role in member.roles if role.name != "@everyone"]
				
				inactive_users.append({
					'member': member,
					'last_message_date': last_message_date,
					'days_inactive': (datetime.now(timezone.utc) - last_message_date).days if last_message_date else "Never",
					'roles': role_names
				})
		
		print(f"Found {len(inactive_users)} inactive members out of {len(all_members)} total members")
		return inactive_users, None
	
	async def get_last_message_date(self, guild, member):
		"""Get the date of the last message sent by a member"""
		last_message_date = None
		cutoff_date = datetime.now(timezone.utc) - timedelta(days=INACTIVE_DAYS_THRESHOLD)
		
		# Check all text channels the member can see
		for channel in guild.text_channels:
			if channel.permissions_for(member).read_messages:
				try:
					# Limit search to recent messages and add delays to avoid rate limits
					async for message in channel.history(limit=1000, oldest_first=False, after=cutoff_date - timedelta(days=1)):
						if message.author == member:
							if last_message_date is None or message.created_at > last_message_date:
								last_message_date = message.created_at
							# If we found a recent message, we can stop checking this channel
							break
					
					# Small delay to help with rate limiting
					await asyncio.sleep(0.05)  # Faster for all members check
					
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
	
	async def apply_inactive_status_all(self, guild, inactive_users):
		"""Apply inactive role for ALL specified users (doesn't remove any roles, just adds INACTIVE)"""
		inactive_role = discord.utils.get(guild.roles, name=INACTIVE_ROLE_NAME)
		
		if not inactive_role:
			# Create inactive role if it doesn't exist
			try:
				inactive_role = await guild.create_role(
					name=INACTIVE_ROLE_NAME,
					color=discord.Color.gray(),
					reason="Created by Inactive User Manager bot (All Members)"
				)
				print(f"Created {INACTIVE_ROLE_NAME} role")
			except discord.Forbidden:
				return f"Error: Bot doesn't have permission to create roles"
		
		results = []
		for user_data in inactive_users:
			member = user_data['member']
			try:
				# Only add inactive role (don't remove other roles for all-members check)
				await member.add_roles(inactive_role, reason=f"Inactive for {INACTIVE_DAYS_THRESHOLD}+ days (All Members Check)")
				
				roles_str = ", ".join(user_data['roles'][:3]) if user_data['roles'] else "No roles"
				if len(user_data['roles']) > 3:
					roles_str += f" (+{len(user_data['roles'])-3} more)"
				
				results.append(f"✅ {member.display_name} ({member.name}) - Roles: {roles_str}")
				
			except discord.Forbidden:
				results.append(f"❌ {member.display_name} ({member.name}) - No permission")
			except Exception as e:
				results.append(f"❌ {member.display_name} ({member.name}) - Error: {e}")
		
		return results

# Initialize the manager
inactive_manager = AllMembersInactiveManager(bot)

@bot.command(name='check_all_inactive')
@commands.has_permissions(manage_roles=True)
async def check_all_inactive_users(ctx):
	"""List ALL users in server who would be marked as inactive (7+ days without messages)"""
	
	# Check if command is in allowed channel
	if COMMAND_CHANNEL_ID and ctx.channel.id != COMMAND_CHANNEL_ID:
		await ctx.send(f"This command can only be used in <#{COMMAND_CHANNEL_ID}>")
		return
	
	await ctx.send("🔍 Checking ALL server members for inactivity... This will take longer for large servers.")
	
	inactive_users, error = await inactive_manager.get_all_inactive_users(ctx.guild)
	
	if error:
		await ctx.send(f"❌ Error: {error}")
		return
	
	if not inactive_users:
		await ctx.send("✅ No inactive users found among all server members!")
		return
	
	# Create embed with inactive users
	embed = discord.Embed(
		title=f"ALL Inactive Users ({len(inactive_users)} found)",
		description=f"ALL server members who haven't sent messages in {INACTIVE_DAYS_THRESHOLD}+ days:",
		color=discord.Color.red()
	)
	
	# Build user list with more compact format
	user_list = []
	max_users_to_show = 100  # Show up to 100 users
	
	for user_data in inactive_users[:max_users_to_show]:
		member = user_data['member']
		days = user_data['days_inactive']
		roles = user_data['roles']
		
		# More compact format to fit more users
		display_name = member.display_name[:15] + "..." if len(member.display_name) > 15 else member.display_name
		
		# Show main role (first non-@everyone role)
		main_role = roles[0] if roles else "No role"
		if len(main_role) > 10:
			main_role = main_role[:10] + "..."
		
		if isinstance(days, int):
			user_list.append(f"• {display_name} [{main_role}] ({days}d)")
		else:
			user_list.append(f"• {display_name} [{main_role}] (Never)")
	
	# Split into multiple fields if needed (Discord limit: 1024 chars per field)
	if user_list:
		# Calculate how many users per field (approximately 20-25 users per field due to role info)
		users_per_field = 20
		total_fields = (len(user_list) + users_per_field - 1) // users_per_field
		
		for field_num in range(total_fields):
			start_idx = field_num * users_per_field
			end_idx = min((field_num + 1) * users_per_field, len(user_list))
			field_users = user_list[start_idx:end_idx]
			
			field_text = "\n".join(field_users)
			
			# Ensure field doesn't exceed Discord's limit
			if len(field_text) > 1000:
				# If still too long, truncate this field
				truncated_users = []
				char_count = 0
				for user_line in field_users:
					if char_count + len(user_line) + 1 > 950:
						truncated_users.append("... (truncated)")
						break
					truncated_users.append(user_line)
					char_count += len(user_line) + 1
				field_text = "\n".join(truncated_users)
			
			field_name = f"Inactive Members ({start_idx + 1}-{end_idx}):" if total_fields > 1 else "Inactive Members:"
			embed.add_field(
				name=field_name,
				value=field_text,
				inline=True if total_fields > 1 else False
			)
	else:
		embed.add_field(
			name="Inactive Members:",
			value="None",
			inline=False
		)
	
	if len(inactive_users) > max_users_to_show:
		embed.add_field(
			name="Note:",
			value=f"Showing first {max_users_to_show} of {len(inactive_users)} total inactive members",
			inline=False
		)
	
	embed.add_field(
		name="Actions that will be taken:",
		value=f"• Add `{INACTIVE_ROLE_NAME}` role\n• **NO roles will be removed** (this checks ALL members)",
		inline=False
	)
	
	embed.set_footer(text="Use !apply_all_inactive to proceed or !cancel_all to abort")
	
	try:
		await ctx.send(embed=embed)
	except discord.HTTPException as e:
		if "Must be 1024 or fewer in length" in str(e):
			# Fallback to simple text message if embed is still too long
			message = f"**ALL Inactive Users Found: {len(inactive_users)}**\n\n"
			message += f"ALL server members who haven't sent messages in {INACTIVE_DAYS_THRESHOLD}+ days:\n"
			
			# Show up to 50 users in fallback text format
			max_fallback_users = min(50, len(inactive_users))
			for i, user_data in enumerate(inactive_users[:max_fallback_users]):
				member = user_data['member']
				days = user_data['days_inactive']
				roles = user_data['roles']
				display_name = member.display_name[:20] + "..." if len(member.display_name) > 20 else member.display_name
				main_role = roles[0] if roles else "No role"
				
				if isinstance(days, int):
					message += f"{i+1}. {display_name} [{main_role}] - {days}d\n"
				else:
					message += f"{i+1}. {display_name} [{main_role}] - Never\n"
			
			if len(inactive_users) > max_fallback_users:
				message += f"\n... and {len(inactive_users) - max_fallback_users} more users\n"
			
			message += f"\n**Actions:** Add `{INACTIVE_ROLE_NAME}` role (NO roles removed)"
			message += f"\n\nUse `!apply_all_inactive` to proceed or `!cancel_all` to abort"
			
			await ctx.send(message)
		else:
			await ctx.send(f"❌ Error sending message: {e}")
			raise
	
	# Store inactive users for potential application
	bot.pending_all_inactive_users = {ctx.guild.id: inactive_users}

@bot.command(name='apply_all_inactive')
@commands.has_permissions(manage_roles=True)
async def apply_all_inactive_status(ctx):
	"""Apply inactive status to ALL users who were previously checked"""
	
	# Check if command is in allowed channel
	if COMMAND_CHANNEL_ID and ctx.channel.id != COMMAND_CHANNEL_ID:
		await ctx.send(f"This command can only be used in <#{COMMAND_CHANNEL_ID}>")
		return
	
	if not hasattr(bot, 'pending_all_inactive_users') or ctx.guild.id not in bot.pending_all_inactive_users:
		await ctx.send("❌ No pending inactive users. Run `!check_all_inactive` first.")
		return
	
	inactive_users = bot.pending_all_inactive_users[ctx.guild.id]
	
	if not inactive_users:
		await ctx.send("❌ No inactive users to process.")
		return
	
	await ctx.send(f"🔄 Applying inactive status to {len(inactive_users)} users...")
	
	results = await inactive_manager.apply_inactive_status_all(ctx.guild, inactive_users)
	
	# Send results
	embed = discord.Embed(
		title="Inactive Status Applied (ALL Members)",
		color=discord.Color.green()
	)
	
	# Split results into success and errors
	success_results = [r for r in results if r.startswith("✅")]
	error_results = [r for r in results if r.startswith("❌")]
	
	if success_results:
		# Split success results into multiple fields if too many
		success_chunks = [success_results[i:i+10] for i in range(0, len(success_results), 10)]
		for i, chunk in enumerate(success_chunks):
			field_name = f"Successfully processed ({len(success_results)} total):" if i == 0 else f"Success (continued {i+1}):"
			embed.add_field(
				name=field_name,
				value="\n".join(chunk),
				inline=False
			)
	
	if error_results:
		embed.add_field(
			name=f"Errors ({len(error_results)}):",
			value="\n".join(error_results[:10]),
			inline=False
		)
	
	await ctx.send(embed=embed)
	
	# Clear pending users
	del bot.pending_all_inactive_users[ctx.guild.id]

@bot.command(name='cancel_all')
@commands.has_permissions(manage_roles=True)
async def cancel_all_inactive_operation(ctx):
	"""Cancel pending ALL inactive user operation"""
	
	if hasattr(bot, 'pending_all_inactive_users') and ctx.guild.id in bot.pending_all_inactive_users:
		del bot.pending_all_inactive_users[ctx.guild.id]
		await ctx.send("✅ ALL inactive user operation cancelled.")
	else:
		await ctx.send("❌ No pending operation to cancel.")

@bot.command(name='help_all_inactive')
async def help_all_inactive(ctx):
	"""Show help for ALL members inactive user management commands"""
	
	embed = discord.Embed(
		title="ALL Members Inactive User Management Bot",
		description="Manages ALL users in server who haven't sent messages in 7+ days",
		color=discord.Color.blue()
	)
	
	embed.add_field(
		name="Commands:",
		value="""
		`!check_all_inactive` - List ALL users who would be marked inactive
		`!apply_all_inactive` - Apply inactive status to checked users
		`!cancel_all` - Cancel pending operation
		`!help_all_inactive` - Show this help message
		""",
		inline=False
	)
	
	embed.add_field(
		name="What happens when applied:",
		value=f"• Adds `{INACTIVE_ROLE_NAME}` role to ALL inactive members\n• **NO roles are removed** (unlike the member-only bot)",
		inline=False
	)
	
	embed.add_field(
		name="Differences from regular bot:",
		value="• Checks **ALL server members**, not just those with member role\n• Shows user's current roles in the list\n• Only adds INACTIVE role, doesn't remove any existing roles",
		inline=False
	)
	
	embed.add_field(
		name="Required Permissions:",
		value="• Manage Roles\n• Read Message History\n• View Channels",
		inline=False
	)
	
	embed.set_footer(text="This bot checks ALL members regardless of their current roles")
	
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
