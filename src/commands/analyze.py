from discord.ext import commands
from utils.user_analyzer import UserAnalyzer
from utils.embed_builder import EmbedBuilder
from core.config import COMMAND_CHANNEL_ID

class AnalyzeCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.analyzer = UserAnalyzer()

    def _check_channel(self, ctx) -> bool:
        return not COMMAND_CHANNEL_ID or ctx.channel.id == COMMAND_CHANNEL_ID

    @commands.command(name='analyze', aliases=['calculate'])
    @commands.has_permissions(manage_roles=True)
    async def analyze(self, ctx):
        if not self._check_channel(ctx):
            await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
            return

        await ctx.send("📊 Analyzing server activity…")
        try:
            member_data, error = await self.analyzer.get_all_member_activity(ctx.guild)
            if error:
                await ctx.send(f"❌ {error}")
                return
            if not member_data:
                await ctx.send("❌ No members to analyze!")
                return

            embed = EmbedBuilder.build_activity_analysis(member_data)
            embed.set_footer(text=f"Analysis completed • {len(member_data)} total members")
            await ctx.send(embed=embed)
        except Exception as e:
            print(f"Error in analyze command: {e}")
            try:
                await ctx.send("❌ An error occurred while analyzing server activity. Please try again.")
            except Exception:
                print("Failed to send error message - likely a network connectivity issue")

async def setup(bot: commands.Bot):
    await bot.add_cog(AnalyzeCog(bot))
