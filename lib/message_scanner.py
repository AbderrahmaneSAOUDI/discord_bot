import discord
import asyncio
from datetime import datetime, timedelta, timezone
from config import INACTIVE_DAYS_THRESHOLD

class MessageScanner:
    """Handles scanning messages for user activity"""
    
    def __init__(self):
        self.cutoff_date = datetime.now(timezone.utc) - timedelta(days=INACTIVE_DAYS_THRESHOLD)
    
    async def get_last_message_date(self, guild, member):
        """Get the date of the last message sent by a member"""
        last_message_date = None
        
        for channel in guild.text_channels:
            if not channel.permissions_for(member).read_messages:
                continue
                
            try:
                # Check recent messages first
                async for message in channel.history(limit=1000, after=self.cutoff_date - timedelta(days=1)):
                    if message.author == member:
                        if last_message_date is None or message.created_at > last_message_date:
                            last_message_date = message.created_at
                        break
                
                # Small delay for rate limiting
                await asyncio.sleep(0.05)
                
            except (discord.Forbidden, discord.HTTPException) as e:
                if hasattr(e, 'status') and e.status == 429:  # Rate limited
                    await asyncio.sleep(1)
                continue
            except Exception:
                continue
        
        return last_message_date
    
    def format_duration(self, last_message_date):
        """Format the duration since last message"""
        if not last_message_date:
            return "Never posted", "Never posted", 999999
        
        duration = datetime.now(timezone.utc) - last_message_date
        days = duration.days
        hours = duration.seconds // 3600
        minutes = (duration.seconds % 3600) // 60
        
        if days > 0:
            duration_str = f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            duration_str = f"{hours}h {minutes}m"
        else:
            duration_str = f"{minutes}m"
        
        status = "Active" if days < 7 else "Inactive"
        return duration_str, status, days
    
    def is_inactive(self, last_message_date):
        """Check if user is inactive based on last message date"""
        return last_message_date is None or last_message_date < self.cutoff_date
