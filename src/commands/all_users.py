from discord.ext import commands
from utils.user_analyzer import UserAnalyzer
from utils.embed_builder import EmbedBuilder
from core.config import COMMAND_CHANNEL_ID

class AllUsersCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.analyzer = UserAnalyzer()

    def _check_channel(self, ctx: commands.Context) -> bool:
        return not COMMAND_CHANNEL_ID or ctx.channel.id == COMMAND_CHANNEL_ID

    @commands.command(name='all')
    @commands.has_permissions(manage_roles=True)
    async def all_users(self, ctx: commands.Context):
        if not self._check_channel(ctx):
            await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
            return

        # Send initial message with warning about comprehensive scan
        initial_msg = await ctx.send(
            "� **STARTING COMPREHENSIVE SERVER SCAN**\n"
            "🔍 This will scan ALL channels for ALL messages from every user\n"
            "⏰ This may take a very long time depending on server size\n"
            "📊 Progress will be shown in console logs\n\n"
            "🔄 **Processing...**"
        )
        
        try:
            inactive_users, error = await self.analyzer.get_inactive_users(ctx.guild, member_role_only=False)
            if error:
                await initial_msg.edit(content=f"❌ {error}")
                return
            
            if not inactive_users:
                await initial_msg.edit(content="✅ **SCAN COMPLETE!**\nNo inactive users found!")
                return

            # Update message with results
            await initial_msg.edit(content=f"✅ **SCAN COMPLETE!**\nFound {len(inactive_users)} inactive users")
            
            embed = EmbedBuilder.build_inactive_list(inactive_users, title_prefix="ALL ", remove_member_role=False)
            embed.set_footer(text="Use !apply_all to proceed or !cancel to abort")
            await ctx.send(embed=embed)
            self.bot.pending[ctx.guild.id] = ('all', inactive_users)
            
        except Exception as e:
            print(f"Error in all_users command: {e}")
            try:
                await initial_msg.edit(content="❌ An error occurred while processing all users. Check console for details.")
            except Exception:
                print("Failed to send error message - likely a network connectivity issue")
