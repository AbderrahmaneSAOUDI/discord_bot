import discord
from config import INACTIVE_ROLE_NAME, MEMBER_ROLE_NAME, INACTIVE_DAYS_THRESHOLD

class EmbedBuilder:
    """Handles building Discord embeds"""
    
    @staticmethod
    def build_inactive_list(inactive_users, title_prefix="", remove_member_role=True):
        """Build embed for inactive users list"""
        embed = discord.Embed(
            title=f"{title_prefix}Inactive Users ({len(inactive_users)} found)",
            description=f"Users who haven't sent messages in {INACTIVE_DAYS_THRESHOLD}+ days:",
            color=discord.Color.orange()
        )
        
        # Build user list
        user_list = []
        for data in inactive_users[:100]:  # Limit to 100
            member = data['member']
            days = data.get('days_inactive', data.get('days', 0))
            role = data.get('main_role', 'No role')
            
            # Format display
            name = member.display_name[:15] + "..." if len(member.display_name) > 15 else member.display_name
            role_display = role[:8] + "..." if len(role) > 8 else role
            
            if isinstance(days, int) and days != 999999:
                user_list.append(f"• {name} [{role_display}] ({days}d)")
            else:
                user_list.append(f"• {name} [{role_display}] (Never)")
        
        # Split into fields
        EmbedBuilder._add_user_fields(embed, user_list)
        
        # Add action info
        actions = f"• Add `{INACTIVE_ROLE_NAME}` role"
        if remove_member_role:
            actions += f"\n• Remove `{MEMBER_ROLE_NAME}` role"
        embed.add_field(name="Actions:", value=actions, inline=False)
        
        return embed
    
    @staticmethod
    def build_activity_analysis(member_data):
        """Build embed for activity analysis"""
        active_count = sum(1 for data in member_data if data['status'] == 'Active')
        inactive_count = sum(1 for data in member_data if data['status'] == 'Inactive')
        never_posted_count = sum(1 for data in member_data if data['status'] == 'Never posted')
        
        embed = discord.Embed(
            title="📊 Last Message Duration Analysis",
            description=f"Analysis of {len(member_data)} server members:",
            color=discord.Color.blue()
        )
        
        # Statistics
        embed.add_field(
            name="📈 Statistics:",
            value=f"🟢 Active (< 7 days): **{active_count}**\n🟡 Inactive (7+ days): **{inactive_count}**\n🔴 Never posted: **{never_posted_count}**",
            inline=False
        )
        
        # Member list
        member_list = []
        for data in member_data[:50]:  # Show top 50
            member = data['member']
            duration_str = data['duration_str']
            status = data['status']
            role = data['main_role']
            
            name = member.display_name[:12] + "..." if len(member.display_name) > 12 else member.display_name
            role_display = role[:8] + "..." if len(role) > 8 else role
            
            emoji = "🟢" if status == "Active" else "🟡" if status == "Inactive" else "🔴"
            member_list.append(f"{emoji} {name} [{role_display}] - {duration_str}")
        
        EmbedBuilder._add_user_fields(embed, member_list, "📋 Most Recent Activity:")
        
        embed.add_field(
            name="🎯 Legend:",
            value="🟢 Active (< 7 days) | 🟡 Inactive (7+ days) | 🔴 Never posted",
            inline=False
        )
        
        return embed
    
    @staticmethod
    def _add_user_fields(embed, user_list, field_name="Users:"):
        """Add user list to embed, splitting into multiple fields if needed"""
        if not user_list:
            embed.add_field(name=field_name, value="None", inline=False)
            return
        
        # Split into chunks
        chunk_size = 25
        chunks = [user_list[i:i+chunk_size] for i in range(0, len(user_list), chunk_size)]
        
        for i, chunk in enumerate(chunks):
            field_text = "\n".join(chunk)
            
            # Truncate if too long
            if len(field_text) > 1000:
                truncated = []
                char_count = 0
                for line in chunk:
                    if char_count + len(line) + 1 > 950:
                        truncated.append("... (truncated)")
                        break
                    truncated.append(line)
                    char_count += len(line) + 1
                field_text = "\n".join(truncated)
            
            if len(chunks) > 1:
                start = i * chunk_size + 1
                end = min((i + 1) * chunk_size, len(user_list))
                name = f"{field_name} ({start}-{end}):"
            else:
                name = field_name
            
            embed.add_field(name=name, value=field_text, inline=len(chunks) > 1)
    
    @staticmethod
    def build_results(results, title="Results"):
        """Build embed for operation results"""
        embed = discord.Embed(title=title, color=discord.Color.green())
        
        success_results = [r for r in results if r.startswith("✅")]
        error_results = [r for r in results if r.startswith("❌")]
        
        if success_results:
            embed.add_field(
                name=f"Success ({len(success_results)}):",
                value="\n".join(success_results[:10]),
                inline=False
            )
        
        if error_results:
            embed.add_field(
                name=f"Errors ({len(error_results)}):",
                value="\n".join(error_results[:10]),
                inline=False
            )
        
        return embed
