from discord.ext import commands
from utils.user_analyzer import UserAnalyzer
from core.config import COMMAND_CHANNEL_ID
import discord

class FullServerCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.analyzer = UserAnalyzer()

    def _check_channel(self, ctx) -> bool:
        return not COMMAND_CHANNEL_ID or ctx.channel.id == COMMAND_CHANNEL_ID

    @commands.command(name='full_server')
    @commands.has_permissions(manage_roles=True)
    async def full_server(self, ctx):
        if not self._check_channel(ctx):
            await ctx.send(f"Use <#{COMMAND_CHANNEL_ID}>")
            return

        await ctx.send("📡 Scanning the whole server for message activity…")
        member_data, error = await self.analyzer.get_all_member_activity(ctx.guild)
        if error:
            await ctx.send(f"❌ {error}")
            return
        # Build a simple embed with red entries for all users: "🔴 name (last message duration)"
        embed = discord.Embed(
            title=f"🔴 Full Server Activity ({len(member_data)} members)",
            description="Last message durations for all members:",
            color=discord.Color.red()
        )
        lines = []
        for d in member_data[:200]:
            name = d['member'].display_name
            duration = d['duration_str']
            lines.append(f"🔴 {name} ({duration})")
        # Split into chunks of 25
        for i in range(0, len(lines), 25):
            chunk = lines[i:i+25]
            embed.add_field(name=f"Users {i+1}-{i+len(chunk)}:", value="\n".join(chunk), inline=False)

        await ctx.send(embed=embed)

async def setup(bot: commands.Bot):
    await bot.add_cog(FullServerCog(bot))
