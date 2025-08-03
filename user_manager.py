"""
User management module for Discord-LeetCode integration
"""
import json
import os
from typing import Dict, Optional, List
from datetime import datetime, timedelta

class UserManager:
    """Manages Discord user to LeetCode username mapping"""
    
    def __init__(self, data_file: str = "user_data.json"):
        self.data_file = data_file
        self.users = {}  # {discord_id: {"leetcode_username": str, "registered_at": datetime}}
        self.load_users()
    
    def load_users(self):
        """Load user data from file"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    # Convert string keys back to int
                    self.users = {int(k): v for k, v in data.items()}
                print(f"📁 Loaded {len(self.users)} registered users")
            else:
                self.users = {}
                print("📁 No existing user data found, starting fresh")
        except Exception as e:
            print(f"❌ Error loading user data: {e}")
            self.users = {}
    
    def save_users(self):
        """Save user data to file"""
        try:
            # Convert int keys to string for JSON serialization
            data = {str(k): v for k, v in self.users.items()}
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            print(f"💾 Saved {len(self.users)} users to {self.data_file}")
        except Exception as e:
            print(f"❌ Error saving user data: {e}")
    
    def register_user(self, discord_id: int, leetcode_username: str) -> bool:
        """Register a Discord user with their LeetCode username"""
        try:
            self.users[discord_id] = {
                "leetcode_username": leetcode_username,
                "registered_at": datetime.utcnow().isoformat()
            }
            self.save_users()
            return True
        except Exception as e:
            print(f"❌ Error registering user: {e}")
            return False
    
    def unregister_user(self, discord_id: int) -> bool:
        """Unregister a Discord user"""
        try:
            if discord_id in self.users:
                del self.users[discord_id]
                self.save_users()
                return True
            return False
        except Exception as e:
            print(f"❌ Error unregistering user: {e}")
            return False
    
    def get_leetcode_username(self, discord_id: int) -> Optional[str]:
        """Get LeetCode username for a Discord user"""
        user_data = self.users.get(discord_id)
        return user_data["leetcode_username"] if user_data else None
    
    def get_discord_id_by_leetcode(self, leetcode_username: str) -> Optional[int]:
        """Get Discord ID by LeetCode username"""
        for discord_id, user_data in self.users.items():
            if user_data["leetcode_username"].lower() == leetcode_username.lower():
                return discord_id
        return None
    
    def is_registered(self, discord_id: int) -> bool:
        """Check if a Discord user is registered"""
        return discord_id in self.users
    
    def get_all_users(self) -> Dict[int, Dict]:
        """Get all registered users"""
        return self.users.copy()
    
    def get_registered_count(self) -> int:
        """Get total number of registered users"""
        return len(self.users)
    
    def get_recent_registrations(self, days: int = 7) -> List[Dict]:
        """Get users registered in the last N days"""
        try:
            cutoff = datetime.utcnow() - timedelta(days=days)
            recent = []
            
            for discord_id, user_data in self.users.items():
                registered_at = datetime.fromisoformat(user_data["registered_at"])
                if registered_at >= cutoff:
                    recent.append({
                        "discord_id": discord_id,
                        "leetcode_username": user_data["leetcode_username"],
                        "registered_at": registered_at
                    })
            
            return sorted(recent, key=lambda x: x["registered_at"], reverse=True)
        except Exception as e:
            print(f"❌ Error getting recent registrations: {e}")
            return []

# Global user manager instance
user_manager = UserManager()
