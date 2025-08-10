from .message_scanner import MessageScanner
from .role_manager import RoleManager

class UserAnalyzer:
    """Analyzes users for inactivity"""
    
    def __init__(self):
        self.scanner = MessageScanner()
    
    async def get_inactive_users(self, guild, member_role_only=True):
        """Get list of inactive users - FULL SERVER SCAN"""
        role_manager = RoleManager(guild)
        inactive_users = []
        
        if member_role_only:
            member_role = role_manager.get_member_role()
            if not member_role:
                return None, f"Member role not found"
            members = [m for m in guild.members if member_role in m.roles and not m.bot]
        else:
            members = [m for m in guild.members if not m.bot]
        
        inactive_role = role_manager.get_inactive_role()
        
        print(f"🚀 STARTING FULL SERVER SCAN for {len(members)} members...")
        print(f"📊 Total text channels to scan: {len(guild.text_channels)}")
        
        for i, member in enumerate(members):
            print(f"\n🔍 Processing member {i+1}/{len(members)}: {member.display_name}")
            
            # Skip if already has inactive role
            if inactive_role and inactive_role in member.roles:
                print(f"⏭️ {member.display_name} already has inactive role, skipping")
                continue
            
            last_message_date = await self.scanner.get_last_message_date(guild, member)
            
            if self.scanner.is_inactive(last_message_date):
                duration_str, status, days = self.scanner.format_duration(last_message_date)
                
                inactive_users.append({
                    'member': member,
                    'last_message_date': last_message_date,
                    'days_inactive': days,
                    'duration_str': duration_str,
                    'status': status,
                    'main_role': role_manager.get_member_roles(member)
                })
                print(f"❌ {member.display_name} is INACTIVE - Last message: {duration_str} ago")
            else:
                duration_str, status, days = self.scanner.format_duration(last_message_date)
                print(f"✅ {member.display_name} is ACTIVE - Last message: {duration_str} ago")
        
        print(f"\n🎯 SCAN COMPLETE! Found {len(inactive_users)} inactive users out of {len(members)} total members")
        return inactive_users, None
    
    async def get_all_member_activity(self, guild):
        """Get activity data for all members"""
        role_manager = RoleManager(guild)
        member_data = []
        
        print(f"Analyzing activity for {len(guild.members)} members...")
        
        for i, member in enumerate(guild.members):
            print(f"Progress: {i+1}/{len(guild.members)} members processed")
            
            if member.bot:
                continue
            
            last_message_date = await self.scanner.get_last_message_date(guild, member)
            duration_str, status, days = self.scanner.format_duration(last_message_date)
            
            member_data.append({
                'member': member,
                'last_message_date': last_message_date,
                'duration_str': duration_str,
                'status': status,
                'days': days,
                'main_role': role_manager.get_member_roles(member)
            })
        
        # Sort by most recent activity
        member_data.sort(key=lambda x: x['days'])
        return member_data, None
    
    async def apply_inactive_status(self, guild, inactive_users, remove_member_role=True):
        """Apply inactive status to users"""
        role_manager = RoleManager(guild)
        results = []
        
        for user_data in inactive_users:
            member = user_data['member']
            success, message = await role_manager.apply_inactive_status(member, remove_member_role)
            
            if success:
                roles_info = f" - Roles: {user_data.get('main_role', 'No role')}" if not remove_member_role else ""
                results.append(f"✅ {member.display_name} ({member.name}){roles_info}")
            else:
                results.append(f"❌ {member.display_name} ({member.name}) - {message}")
        
        return results
