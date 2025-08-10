import discord
import asyncio
from datetime import datetime, timedelta, timezone
from core.config import INACTIVE_DAYS_THRESHOLD

class MessageScanner:
    """Handles scanning messages for user activity"""
    
    def __init__(self):
        self.cutoff_date = datetime.now(timezone.utc) - timedelta(days=INACTIVE_DAYS_THRESHOLD)
    
    async def get_last_message_date(self, guild, member):
        """Get the date of the last message sent by a member - FULL SCAN OF ALL CHANNELS"""
        last_message_date = None
        total_channels = len(guild.text_channels)
        processed_channels = 0
        
        print(f"🔍 Scanning ALL channels for {member.display_name}...")
        
        # Scan regular text channels
        for channel in guild.text_channels:
            processed_channels += 1
            print(f"  📂 Scanning {channel.name} ({processed_channels}/{total_channels})...")
            
            if not channel.permissions_for(guild.me).read_message_history:
                print(f"    ⚠️ No permission to read {channel.name}")
                continue
                
            try:
                message_count = 0
                # Scan ALL messages in this channel (no limit!)
                async for message in channel.history(limit=None):
                    message_count += 1
                    if message_count % 1000 == 0:
                        print(f"    📊 Scanned {message_count} messages in {channel.name}...")
                    
                    if message.author == member:
                        if last_message_date is None or message.created_at > last_message_date:
                            last_message_date = message.created_at
                            print(f"    ✅ Found message from {member.display_name} in {channel.name} at {last_message_date}")
                
                print(f"    ✅ Finished scanning {channel.name} ({message_count} total messages)")
                
                # Also scan threads in this channel
                if hasattr(channel, 'threads'):
                    async for thread in channel.archived_threads(limit=None):
                        await self._scan_thread(thread, member, last_message_date)
                    
                    for thread in channel.threads:
                        last_message_date = await self._scan_thread(thread, member, last_message_date) or last_message_date
                
                # Longer delay for rate limiting when doing full scans
                await asyncio.sleep(0.2)
                
            except (discord.Forbidden, discord.HTTPException) as e:
                if hasattr(e, 'status') and e.status == 429:  # Rate limited
                    print(f"    ⏳ Rate limited on {channel.name}, waiting...")
                    await asyncio.sleep(2)
                else:
                    print(f"    ❌ Error accessing {channel.name}: {e}")
                continue
            except Exception as e:
                print(f"    ❌ Unexpected error in {channel.name}: {e}")
                continue
        
        # Scan forum channels if they exist
        forum_channels = [ch for ch in guild.channels if hasattr(ch, 'type') and str(ch.type) == 'forum']
        if forum_channels:
            print(f"  🧵 Scanning {len(forum_channels)} forum channels...")
            for forum in forum_channels:
                try:
                    async for thread in forum.archived_threads(limit=None):
                        last_message_date = await self._scan_thread(thread, member, last_message_date) or last_message_date
                except Exception as e:
                    print(f"    ❌ Error scanning forum {forum.name}: {e}")
        
        if last_message_date:
            print(f"✅ Final result for {member.display_name}: Last message at {last_message_date}")
        else:
            print(f"❌ No messages found for {member.display_name} in any channel")
        
        return last_message_date
    
    async def _scan_thread(self, thread, member, current_last_date):
        """Scan a thread for messages from the member"""
        try:
            if not thread.permissions_for(thread.guild.me).read_message_history:
                return current_last_date
            
            print(f"    🧵 Scanning thread: {thread.name}")
            message_count = 0
            thread_last_date = current_last_date
            
            async for message in thread.history(limit=None):
                message_count += 1
                if message.author == member:
                    if thread_last_date is None or message.created_at > thread_last_date:
                        thread_last_date = message.created_at
                        print(f"      ✅ Found message from {member.display_name} in thread {thread.name} at {message.created_at}")
            
            print(f"    ✅ Finished thread {thread.name} ({message_count} messages)")
            await asyncio.sleep(0.1)  # Small delay for threads
            return thread_last_date
            
        except Exception as e:
            print(f"    ❌ Error scanning thread {thread.name}: {e}")
            return current_last_date
    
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
