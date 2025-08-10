import discord
from core.config import INACTIVE_ROLE_NAME, MEMBER_ROLE_NAME

class RoleManager:
    """Handles role management operations"""
    
    def __init__(self, guild):
        self.guild = guild
    
    def get_member_role(self):
        """Get the member role"""
        return discord.utils.get(self.guild.roles, name=MEMBER_ROLE_NAME)
    
    def get_inactive_role(self):
        """Get the inactive role"""
        return discord.utils.get(self.guild.roles, name=INACTIVE_ROLE_NAME)
    
    async def create_inactive_role(self):
        """Create inactive role if it doesn't exist"""
        try:
            return await self.guild.create_role(
                name=INACTIVE_ROLE_NAME,
                color=discord.Color.gray(),
                reason="Created by Inactive User Manager bot"
            )
        except discord.Forbidden:
            return None
    
    async def apply_inactive_status(self, member, remove_member_role=True):
        """Apply inactive status to a member"""
        inactive_role = self.get_inactive_role()
        if not inactive_role:
            inactive_role = await self.create_inactive_role()
            if not inactive_role:
                return False, "No permission to create roles"
        
        try:
            # Add inactive role
            from core.config import INACTIVE_DAYS_THRESHOLD
            await member.add_roles(inactive_role, reason=f"Inactive for {INACTIVE_DAYS_THRESHOLD}+ days")
            
            # Remove member role if requested
            if remove_member_role:
                member_role = self.get_member_role()
                if member_role and member_role in member.roles:
                    await member.remove_roles(member_role, reason=f"Inactive for {INACTIVE_DAYS_THRESHOLD}+ days")
            
            return True, "Success"
            
        except discord.Forbidden:
            return False, "No permission"
        except Exception as e:
            return False, str(e)
    
    def get_member_roles(self, member):
        """Get formatted role names for a member"""
        role_names = [role.name for role in member.roles if role.name != "@everyone"]
        return role_names[0] if role_names else "No role"
