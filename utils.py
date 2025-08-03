"""
Utility functions for the LeetCode Discord Bot
"""
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional

def format_duration(seconds: int) -> str:
    """Format duration in seconds to human readable format"""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}m {seconds % 60}s"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}m"

def format_rank(rank: int) -> str:
    """Format rank with appropriate emoji"""
    if rank == 1:
        return "🥇 1st"
    elif rank == 2:
        return "🥈 2nd"
    elif rank == 3:
        return "🥉 3rd"
    elif rank <= 10:
        return f"🏆 {rank}th"
    elif rank <= 100:
        return f"🎯 {rank}th"
    else:
        return f"📊 {rank}th"

def format_score(score: int) -> str:
    """Format score with appropriate emoji"""
    if score >= 15:  # All 4 problems (typical max)
        return f"💯 {score}"
    elif score >= 12:  # 3 problems
        return f"🔥 {score}"
    elif score >= 7:   # 2 problems
        return f"⭐ {score}"
    elif score >= 3:   # 1 problem
        return f"✨ {score}"
    else:
        return f"📝 {score}"

def calculate_problems_solved(score: int) -> str:
    """Estimate problems solved based on score"""
    # This is a rough estimation based on typical contest scoring
    if score >= 15:
        return "4 problems"
    elif score >= 12:
        return "3 problems"
    elif score >= 7:
        return "2 problems"
    elif score >= 3:
        return "1 problem"
    else:
        return "0 problems"

def is_recent_contest(contest_time: datetime, hours: int = 24) -> bool:
    """Check if contest happened within specified hours"""
    if not contest_time:
        return False
    
    now = datetime.utcnow()
    cutoff = now - timedelta(hours=hours)
    return contest_time >= cutoff

def get_medal_emoji(rank: int) -> str:
    """Get medal emoji based on rank"""
    if rank == 1:
        return "🥇"
    elif rank == 2:
        return "🥈"
    elif rank == 3:
        return "🥉"
    elif rank <= 10:
        return "🏆"
    elif rank <= 100:
        return "🎯"
    else:
        return "📊"

def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to fit Discord embed limits"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def parse_discord_mention(mention: str) -> Optional[int]:
    """Parse Discord user mention to get user ID"""
    if mention.startswith('<@') and mention.endswith('>'):
        # Remove <@ and > and handle <@! for nicknames
        user_id_str = mention[2:-1]
        if user_id_str.startswith('!'):
            user_id_str = user_id_str[1:]
        try:
            return int(user_id_str)
        except ValueError:
            return None
    return None

def validate_leetcode_username(username: str) -> bool:
    """Basic validation for LeetCode username"""
    if not username:
        return False
    
    # Basic checks - LeetCode usernames are typically alphanumeric with some special chars
    if len(username) < 1 or len(username) > 30:
        return False
    
    # Allow alphanumeric, underscore, hyphen
    allowed_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-')
    return all(c in allowed_chars for c in username)

def create_embed_field_safe(name: str, value: str, inline: bool = False) -> Dict[str, any]:
    """Create embed field with safe length limits"""
    # Discord embed field limits
    MAX_FIELD_NAME = 256
    MAX_FIELD_VALUE = 1024
    
    safe_name = truncate_text(name, MAX_FIELD_NAME)
    safe_value = truncate_text(value, MAX_FIELD_VALUE)
    
    # Ensure value is not empty
    if not safe_value.strip():
        safe_value = "No data available"
    
    return {
        "name": safe_name,
        "value": safe_value,
        "inline": inline
    }

def get_contest_difficulty_color(score: int) -> int:
    """Get embed color based on contest performance"""
    if score >= 15:
        return 0x00ff00  # Green - Excellent
    elif score >= 12:
        return 0x00ff87  # Light green - Great
    elif score >= 7:
        return 0xffaa00  # Orange - Good
    elif score >= 3:
        return 0xff6b35  # Red-orange - Okay
    else:
        return 0x999999  # Gray - Poor

def format_relative_time(dt: datetime) -> str:
    """Format datetime as Discord relative timestamp"""
    timestamp = int(dt.timestamp())
    return f"<t:{timestamp}:R>"

def format_absolute_time(dt: datetime) -> str:
    """Format datetime as Discord absolute timestamp"""
    timestamp = int(dt.timestamp())
    return f"<t:{timestamp}:F>"

class BotStats:
    """Helper class for tracking bot statistics"""
    
    def __init__(self):
        self.stats_file = "bot_stats.json"
        self.stats = self.load_stats()
    
    def load_stats(self) -> Dict:
        """Load bot statistics from file"""
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading stats: {e}")
        
        return {
            "commands_used": 0,
            "users_helped": set(),
            "start_time": datetime.utcnow().isoformat(),
            "last_updated": datetime.utcnow().isoformat()
        }
    
    def save_stats(self):
        """Save bot statistics to file"""
        try:
            # Convert set to list for JSON serialization
            stats_to_save = self.stats.copy()
            if "users_helped" in stats_to_save:
                stats_to_save["users_helped"] = list(stats_to_save["users_helped"])
            
            stats_to_save["last_updated"] = datetime.utcnow().isoformat()
            
            with open(self.stats_file, 'w') as f:
                json.dump(stats_to_save, f, indent=2)
        except Exception as e:
            print(f"Error saving stats: {e}")
    
    def increment_command_usage(self, user_id: int):
        """Increment command usage counter"""
        self.stats["commands_used"] = self.stats.get("commands_used", 0) + 1
        if "users_helped" not in self.stats:
            self.stats["users_helped"] = set()
        self.stats["users_helped"].add(user_id)
        self.save_stats()
    
    def get_uptime(self) -> timedelta:
        """Get bot uptime"""
        try:
            start_time = datetime.fromisoformat(self.stats["start_time"])
            return datetime.utcnow() - start_time
        except:
            return timedelta(0)

# Global stats instance
bot_stats = BotStats()
