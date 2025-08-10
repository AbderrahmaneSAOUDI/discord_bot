from discord.ext import commands
from lib.user_analyzer import UserAnalyzer
from lib.embed_builder import EmbedBuilder
from config import COMMAND_CHANNEL_ID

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

        await ctx.send("🔍 Checking ALL server users for inactivity…")
        inactive_users, error = await self.analyzer.get_inactive_users(ctx.guild, member_role_only=False)
        if error:
            await ctx.send(f"❌ {error}")
            return
        if not inactive_users:
            await ctx.send("✅ No inactive users found!")
            return

        embed = EmbedBuilder.build_inactive_list(inactive_users, title_prefix="ALL ", remove_member_role=False)
        embed.set_footer(text="Use !apply_all to proceed or !cancel to abort")
        await ctx.send(embed=embed)
        self.bot.pending[ctx.guild.id] = ('all', inactive_users)
