from discord.ext import commands
from utils.user_analyzer import UserAnalyzer
from utils.embed_builder import EmbedBuilder
from core.config import COMMAND_CHANNEL_ID

class InactiveCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.analyzer = UserAnalyzer()

    def _check_channel(self, ctx: commands.Context) -> bool:
        return not COMMAND_CHANNEL_ID or ctx.channel.id == COMMAND_CHANNEL_ID

    @commands.command(name='inactive')
    @commands.has_permissions(manage_roles=True)
    async def inactive(self, ctx: commands.Context):
        if not self._check_channel(ctx):
            await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
            return

        await ctx.send("🔍 Checking member-role users for inactivity…")
        try:
            inactive_users, error = await self.analyzer.get_inactive_users(ctx.guild, member_role_only=True)
            if error:
                await ctx.send(f"❌ {error}")
                return
            if not inactive_users:
                await ctx.send("✅ No inactive members found!")
                return

            embed = EmbedBuilder.build_inactive_list(inactive_users, remove_member_role=True)
            embed.set_footer(text="Use !apply to proceed or !cancel to abort")
            await ctx.send(embed=embed)
            self.bot.pending[ctx.guild.id] = ('members', inactive_users)
        except Exception as e:
            print(f"Error in inactive command: {e}")
            try:
                await ctx.send("❌ An error occurred while processing inactive users. Please try again.")
            except Exception:
                print("Failed to send error message - likely a network connectivity issue")
