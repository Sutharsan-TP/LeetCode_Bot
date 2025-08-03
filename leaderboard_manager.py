import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import pytz

class LeaderboardManager:
    def __init__(self, data_file="leaderboard_users.json"):
        self.data_file = data_file
        self.users_data = {}
        self.load_data()
    
    def load_data(self):
        """Load user data from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    self.users_data = json.load(f)
                print(f"📂 Loaded {len(self.users_data)} users from leaderboard data")
            except Exception as e:
                print(f"Error loading leaderboard data: {e}")
                self.users_data = {}
        else:
            self.users_data = {}
    
    def save_data(self):
        """Save user data to JSON file"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.users_data, f, indent=2, default=str)
            print(f"💾 Saved {len(self.users_data)} users to leaderboard data")
        except Exception as e:
            print(f"Error saving leaderboard data: {e}")
    
    def add_users(self, usernames: List[str]) -> Dict[str, str]:
        """Add multiple users to the tracking list"""
        results = {"added": [], "already_exists": [], "failed": []}
        
        for username in usernames:
            username = username.strip()
            if username in self.users_data:
                results["already_exists"].append(username)
            else:
                self.users_data[username] = {
                    "username": username,
                    "added_date": datetime.now(pytz.timezone('Asia/Kolkata')).isoformat(),
                    "last_updated": None,
                    "data": {}
                }
                results["added"].append(username)
        
        if results["added"]:
            self.save_data()
        
        return results
    
    def remove_users(self, usernames: List[str]) -> Dict[str, str]:
        """Remove users from the tracking list"""
        results = {"removed": [], "not_found": []}
        
        for username in usernames:
            username = username.strip()
            if username in self.users_data:
                del self.users_data[username]
                results["removed"].append(username)
            else:
                results["not_found"].append(username)
        
        if results["removed"]:
            self.save_data()
        
        return results
    
    def get_all_usernames(self) -> List[str]:
        """Get list of all tracked usernames"""
        return list(self.users_data.keys())
    
    def get_user_count(self) -> int:
        """Get total number of tracked users"""
        return len(self.users_data)
    
    def update_user_data(self, username: str, leetcode_data: dict):
        """Update cached data for a user"""
        if username in self.users_data:
            self.users_data[username]["data"] = leetcode_data
            self.users_data[username]["last_updated"] = datetime.now(pytz.timezone('Asia/Kolkata')).isoformat()
            self.save_data()
    
    def get_user_data(self, username: str) -> dict:
        """Get cached data for a user"""
        return self.users_data.get(username, {}).get("data", {})
    
    def get_last_updated(self, username: str) -> str:
        """Get when user data was last updated"""
        return self.users_data.get(username, {}).get("last_updated")
    
    def clear_all_data(self):
        """Clear all user data (owner only operation)"""
        self.users_data = {}
        self.save_data()

# Global instance
leaderboard_manager = LeaderboardManager()
