from discord.ext import commands
from lib.user_analyzer import UserAnalyzer
from lib.embed_builder import EmbedBuilder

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
        results = await self.analyzer.apply_inactive_status(ctx.guild, users, remove_member_role=True)
        embed = EmbedBuilder.build_results(results, title="Inactive Status Applied (Members)")
        await ctx.send(embed=embed)
        del self.bot.pending[ctx.guild.id]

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
        results = await self.analyzer.apply_inactive_status(ctx.guild, users, remove_member_role=False)
        embed = EmbedBuilder.build_results(results, title="Inactive Status Applied (ALL Users)")
        await ctx.send(embed=embed)
        del self.bot.pending[ctx.guild.id]

    @commands.command(name='cancel')
    @commands.has_permissions(manage_roles=True)
    async def cancel(self, ctx):
        if ctx.guild.id in getattr(self.bot, 'pending', {}):
            del self.bot.pending[ctx.guild.id]
            await ctx.send("✅ Operation cancelled.")
        else:
            await ctx.send("❌ No pending operation.")

    @commands.command(name='custom_help')
    async def custom_help(self, ctx):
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
• `!full_server` – List users who never posted
            """.strip()
        )

async def setup(bot: commands.Bot):
    await bot.add_cog(ManageCog(bot))
