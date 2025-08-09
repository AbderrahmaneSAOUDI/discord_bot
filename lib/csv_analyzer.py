import csv
import os
from datetime import datetime, timedelta, timezone
from collections import defaultdict, Counter
import asyncio
import discord
from lib.message_scanner import MessageScanner

class CSVAnalyzer:
    """Comprehensive member analytics for CSV export"""
    
    def __init__(self):
        self.scanner = MessageScanner()
    
    async def generate_member_analytics(self, guild):
        """Generate comprehensive analytics for all members"""
        print(f"Starting comprehensive analysis of {len(guild.members)} members...")
        
        member_data = []
        current_time = datetime.now(timezone.utc)
        
        for i, member in enumerate(guild.members):
            print(f"Progress: {i+1}/{len(guild.members)} members analyzed")
            
            if member.bot:
                continue
            
            # Get comprehensive member data
            data = await self._analyze_member(guild, member, current_time)
            member_data.append(data)
            
            # Small delay to avoid rate limits
            await asyncio.sleep(0.1)
        
        print(f"Analysis completed for {len(member_data)} members")
        return member_data
    
    async def _analyze_member(self, guild, member, current_time):
        """Analyze a single member comprehensively"""
        data = {
            # Basic Info (5 columns)
            'user_id': member.id,
            'username': member.name,
            'display_name': member.display_name,
            'discriminator': member.discriminator if member.discriminator != '0' else 'None',
            'account_created': member.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            
            # Server Info (5 columns)
            'joined_server': member.joined_at.strftime('%Y-%m-%d %H:%M:%S') if member.joined_at else 'Unknown',
            'days_in_server': (current_time - member.joined_at).days if member.joined_at else 0,
            'nickname': member.nick if member.nick else 'None',
            'is_owner': 'Yes' if member.id == guild.owner_id else 'No',
            'premium_since': member.premium_since.strftime('%Y-%m-%d %H:%M:%S') if member.premium_since else 'Never',
            
            # Role Info (3 columns)
            'roles_count': len([r for r in member.roles if r.name != '@everyone']),
            'highest_role': member.top_role.name if member.top_role.name != '@everyone' else 'None',
            'all_roles': ', '.join([r.name for r in member.roles if r.name != '@everyone']) or 'None',
            
            # Status Info (2 columns)
            'status': str(member.status),
            'activity': str(member.activity.name) if member.activity else 'None',
        }
        
        # Message Analytics (15 columns)
        message_stats = await self._get_message_statistics(guild, member, current_time)
        data.update(message_stats)
        
        return data
    
    async def _get_message_statistics(self, guild, member, current_time):
        """Get detailed message statistics for a member"""
        stats = {
            'last_message_date': 'Never',
            'days_since_last_message': 999999,
            'total_messages': 0,
            'messages_last_7_days': 0,
            'messages_last_30_days': 0,
            'most_active_channel': 'None',
            'most_active_channel_messages': 0,
            'channels_posted_in': 0,
            'average_messages_per_day': 0.0,
            'first_message_date': 'Never',
            'longest_inactive_period_days': 0,
            'most_active_day_of_week': 'None',
            'most_active_hour': 'None',
            'activity_status': 'Never Posted',
            'message_streak_days': 0
        }
        
        last_message_date = None
        first_message_date = None
        channel_message_count = defaultdict(int)
        daily_messages = defaultdict(int)
        hourly_messages = defaultdict(int)
        weekly_messages = defaultdict(int)
        message_dates = []
        
        cutoff_7_days = current_time - timedelta(days=7)
        cutoff_30_days = current_time - timedelta(days=30)
        
        for channel in guild.text_channels:
            if not channel.permissions_for(member).read_messages:
                continue
            
            try:
                # Check recent messages (last 30 days)
                async for message in channel.history(limit=2000, after=cutoff_30_days):
                    if message.author == member:
                        message_date = message.created_at
                        message_dates.append(message_date)
                        channel_message_count[channel.name] += 1
                        
                        # Track daily and hourly patterns
                        day_key = message_date.strftime('%Y-%m-%d')
                        daily_messages[day_key] += 1
                        hourly_messages[message_date.hour] += 1
                        weekly_messages[message_date.strftime('%A')] += 1
                        
                        # Update last message
                        if last_message_date is None or message_date > last_message_date:
                            last_message_date = message_date
                        
                        # Update first message (in this period)
                        if first_message_date is None or message_date < first_message_date:
                            first_message_date = message_date
                
                # If no recent messages, check older messages (limited)
                if not message_dates:
                    async for message in channel.history(limit=100):
                        if message.author == member:
                            message_date = message.created_at
                            if last_message_date is None or message_date > last_message_date:
                                last_message_date = message_date
                            if first_message_date is None or message_date < first_message_date:
                                first_message_date = message_date
                            break
                
                await asyncio.sleep(0.05)  # Rate limit protection
                
            except (discord.Forbidden, discord.HTTPException):
                continue
            except Exception:
                continue
        
        # Calculate statistics
        if message_dates:
            stats['total_messages'] = len(message_dates)
            stats['messages_last_7_days'] = sum(1 for d in message_dates if d >= cutoff_7_days)
            stats['messages_last_30_days'] = len(message_dates)  # All are within 30 days
            stats['channels_posted_in'] = len(channel_message_count)
            
            # Most active channel
            if channel_message_count:
                most_active_channel = max(channel_message_count.items(), key=lambda x: x[1])
                stats['most_active_channel'] = most_active_channel[0]
                stats['most_active_channel_messages'] = most_active_channel[1]
            
            # Time-based patterns
            if hourly_messages:
                stats['most_active_hour'] = f"{max(hourly_messages.items(), key=lambda x: x[1])[0]}:00"
            if weekly_messages:
                stats['most_active_day_of_week'] = max(weekly_messages.items(), key=lambda x: x[1])[0]
            
            # Calculate average messages per day
            if first_message_date and last_message_date:
                days_active = max(1, (last_message_date - first_message_date).days)
                stats['average_messages_per_day'] = round(len(message_dates) / days_active, 2)
        
        # Last message info
        if last_message_date:
            stats['last_message_date'] = last_message_date.strftime('%Y-%m-%d %H:%M:%S')
            days_since = (current_time - last_message_date).days
            stats['days_since_last_message'] = days_since
            
            # Activity status
            if days_since < 1:
                stats['activity_status'] = 'Very Active'
            elif days_since < 7:
                stats['activity_status'] = 'Active'
            elif days_since < 30:
                stats['activity_status'] = 'Moderately Active'
            elif days_since < 90:
                stats['activity_status'] = 'Inactive'
            else:
                stats['activity_status'] = 'Very Inactive'
        
        if first_message_date:
            stats['first_message_date'] = first_message_date.strftime('%Y-%m-%d %H:%M:%S')
        
        # Calculate message streak (consecutive days with messages)
        if daily_messages:
            sorted_days = sorted(daily_messages.keys(), reverse=True)
            streak = 0
            yesterday = current_time.date()
            
            for day_str in sorted_days:
                day_date = datetime.strptime(day_str, '%Y-%m-%d').date()
                if (yesterday - day_date).days <= 1:
                    streak += 1
                    yesterday = day_date
                else:
                    break
            stats['message_streak_days'] = streak
        
        return stats
    
    def save_to_csv(self, member_data, guild_name):
        """Save member data to CSV file"""
        if not member_data:
            return None
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"csv/member_analytics_{guild_name}_{timestamp}.csv"
        
        # Ensure csv directory exists
        os.makedirs('csv', exist_ok=True)
        
        # Define all 30 columns
        fieldnames = [
            # Basic Info (5)
            'user_id', 'username', 'display_name', 'discriminator', 'account_created',
            # Server Info (5)
            'joined_server', 'days_in_server', 'nickname', 'is_owner', 'premium_since',
            # Role Info (3)
            'roles_count', 'highest_role', 'all_roles',
            # Status Info (2)
            'status', 'activity',
            # Message Analytics (15)
            'last_message_date', 'days_since_last_message', 'total_messages',
            'messages_last_7_days', 'messages_last_30_days', 'most_active_channel',
            'most_active_channel_messages', 'channels_posted_in', 'average_messages_per_day',
            'first_message_date', 'longest_inactive_period_days', 'most_active_day_of_week',
            'most_active_hour', 'activity_status', 'message_streak_days'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(member_data)
        
        return filename
