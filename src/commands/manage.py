from discord.ext import commands
from utils.user_analyzer import UserAnalyzer
from utils.embed_builder import EmbedBuilder

class ManageCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.analyzer = UserAnalyzer()

    @commands.command(name='apply')
    @commands.has_permissions(manage_roles=True)
    async def apply(self, ctx):
        if ctx.guild.id not in getattr(self.bot, 'pending', {}):
            await ctx.send("❌ Nothing to apply. Run `!inactive` first.")
            return
        operation_type, users = self.bot.pending[ctx.guild.id]
        if operation_type != 'members':
            await ctx.send("❌ Use `!apply_all` for ALL users operation.")
            return

        await ctx.send(f"🔄 Processing {len(users)} users…")
        try:
            results = await self.analyzer.apply_inactive_status(ctx.guild, users, remove_member_role=True)
            embed = EmbedBuilder.build_results(results, title="Inactive Status Applied (Members)")
            await ctx.send(embed=embed)
            del self.bot.pending[ctx.guild.id]
        except Exception as e:
            print(f"Error in apply command: {e}")
            try:
                await ctx.send("❌ An error occurred while applying changes. Please try again.")
            except Exception:
                print("Failed to send error message - likely a network connectivity issue")

    @commands.command(name='apply_all')
    @commands.has_permissions(manage_roles=True)
    async def apply_all(self, ctx):
        if ctx.guild.id not in getattr(self.bot, 'pending', {}):
            await ctx.send("❌ Nothing to apply. Run `!all` first.")
            return
        operation_type, users = self.bot.pending[ctx.guild.id]
        if operation_type != 'all':
            await ctx.send("❌ Use `!apply` for member-role operation.")
            return

        await ctx.send(f"🔄 Processing {len(users)} users…")
        try:
            results = await self.analyzer.apply_inactive_status(ctx.guild, users, remove_member_role=False)
            embed = EmbedBuilder.build_results(results, title="Inactive Status Applied (ALL Users)")
            await ctx.send(embed=embed)
            del self.bot.pending[ctx.guild.id]
        except Exception as e:
            print(f"Error in apply_all command: {e}")
            try:
                await ctx.send("❌ An error occurred while applying changes. Please try again.")
            except Exception:
                print("Failed to send error message - likely a network connectivity issue")

    @commands.command(name='cancel')
    @commands.has_permissions(manage_roles=True)
    async def cancel(self, ctx):
        if ctx.guild.id in getattr(self.bot, 'pending', {}):
            del self.bot.pending[ctx.guild.id]
            await ctx.send("✅ Operation cancelled.")
        else:
            await ctx.send("❌ No pending operation.")

    @commands.command(name='help', aliases=['commands', 'custom_help'])
    async def help_command(self, ctx):
        """Comprehensive help command showing all available bot commands"""
        import discord
        from core.config import INACTIVE_DAYS_THRESHOLD, INACTIVE_ROLE_NAME, MEMBER_ROLE_NAME, COMMAND_CHANNEL_ID
        
        # Main embed
        embed = discord.Embed(
            title="🤖 Inactive User Manager Bot",
            description="A comprehensive Discord bot for managing inactive users and analyzing server activity.",
            color=discord.Color.blue(),
            timestamp=ctx.message.created_at
        )
        
        # Add bot info
        embed.set_author(name="Bot Commands & Features", icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        embed.set_thumbnail(url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        
        # Core Commands
        embed.add_field(
            name="🔍 **Analysis Commands**",
            value=(
                "**`!inactive`** - Check users with member role for inactivity\n"
                "**`!all`** - Check ALL server users for inactivity\n"
                "**`!analyze`** (or `!calculate`) - Detailed activity analysis with statistics\n"
                "**`!full_server`** - List all users with their last message times"
            ),
            inline=False
        )
        
        # Management Commands
        embed.add_field(
            name="⚙️ **Management Commands**",
            value=(
                "**`!apply`** - Apply inactive role to member-role users (removes member role)\n"
                "**`!apply_all`** - Apply inactive role to ALL users (keeps existing roles)\n"
                "**`!cancel`** - Cancel any pending operation"
            ),
            inline=False
        )
        
        # Help Commands
        embed.add_field(
            name="❓ **Information Commands**",
            value=(
                "**`!help`** (or `!commands`) - Show this help message"
            ),
            inline=False
        )
        
        # Configuration Info
        config_info = (
            f"📅 **Inactive Threshold:** {INACTIVE_DAYS_THRESHOLD} days\n"
            f"🏷️ **Inactive Role:** `{INACTIVE_ROLE_NAME}`\n"
            f"👥 **Member Role:** `{MEMBER_ROLE_NAME}`"
        )
        if COMMAND_CHANNEL_ID:
            config_info += f"\n📢 **Command Channel:** <#{COMMAND_CHANNEL_ID}>"
        else:
            config_info += "\n📢 **Command Channel:** Any channel"
            
        embed.add_field(
            name="⚙️ **Bot Configuration**",
            value=config_info,
            inline=False
        )
        
        # Workflow
        embed.add_field(
            name="🔄 **Typical Workflow**",
            value=(
                "**1.** Use `!inactive` or `!all` to scan for inactive users\n"
                "**2.** Review the results in the generated embed\n"
                "**3.** Use `!apply` or `!apply_all` to confirm changes\n"
                "**4.** Use `!cancel` if you want to abort the operation"
            ),
            inline=False
        )
        
        # Permissions & Notes
        embed.add_field(
            name="🔐 **Permissions & Notes**",
            value=(
                "• **Required Permission:** `Manage Roles`\n"
                "• Bot needs `Manage Roles`, `Read Message History`, `View Channels`\n"
                "• Operations are queued - only one pending operation per server\n"
                "• Bot automatically handles network reconnections\n"
                "• All scans respect Discord rate limits"
            ),
            inline=False
        )
        
        # Examples
        embed.add_field(
            name="💡 **Usage Examples**",
            value=(
                "**Basic Usage:**\n"
                "`!inactive` → `!apply` (for member-role users)\n"
                "`!all` → `!apply_all` (for all users)\n\n"
                "**Analysis Only:**\n"
                "`!analyze` (detailed statistics)\n"
                "`!full_server` (full member list)"
            ),
            inline=False
        )
        
        # Footer with additional info
        embed.set_footer(
            text=f"Serving {len(self.bot.guilds)} server(s) • Use commands responsibly",
            icon_url=ctx.guild.icon.url if ctx.guild.icon else None
        )
        
        try:
            await ctx.send(embed=embed)
        except Exception as e:
            print(f"Error sending help embed: {e}")
            # Fallback to simple text if embed fails
            try:
                await ctx.send(
                    f"🤖 **Inactive User Manager Bot**\n\n"
                    f"**Commands:** `!inactive`, `!all`, `!analyze`, `!apply`, `!apply_all`, `!cancel`, `!full_server`\n"
                    f"**Threshold:** {INACTIVE_DAYS_THRESHOLD} days | **Inactive Role:** `{INACTIVE_ROLE_NAME}`\n"
                    f"**Required Permission:** Manage Roles\n\n"
                    f"**Workflow:** Run scan command → Review results → Use apply command"
                )
            except Exception:
                print("Failed to send fallback help message - likely a network connectivity issue")

async def setup(bot: commands.Bot):
    await bot.add_cog(ManageCog(bot))
