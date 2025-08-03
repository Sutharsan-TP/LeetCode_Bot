import json
import asyncio
from datetime import datetime
from supabase import create_client, Client
from leetcode_api import LeetCodeAPI
from heatmap_generator import generate_heatmap_data
import time

# Supabase configuration
SUPABASE_URL = "https://sfezqkprdmhthmryuenw.supabase.co"
SUPABASE_SERVICE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNmZXpxa3ByZG1odGhtcnl1ZW53Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTczNTM3OTM1NCwiZXhwIjoyMDUwOTU1MzU0fQ.HmAoJw-vgkGUzlHd6zLLNbQvZl7A-g5NjKwrQLYHOcY"

class SupabaseLeetCodeCollector:
    def __init__(self):
        """Initialize the Supabase LeetCode data collector"""
        self.api = LeetCodeAPI()
        self.supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        
    def calculate_skill_level(self, profile):
        """Calculate skill level based on problems solved and acceptance rate"""
        total_solved = profile.get('total_solved', 0)
        acceptance_rate = profile.get('overall_acceptance_rate', 0)
        
        if total_solved >= 500 and acceptance_rate >= 80:
            return 'Expert'
        elif total_solved >= 200 and acceptance_rate >= 70:
            return 'Advanced'
        elif total_solved >= 50 and acceptance_rate >= 60:
            return 'Intermediate'
        else:
            return 'Beginner'
    
    def calculate_completion_percentage(self, solved, total_available):
        """Calculate completion percentage for difficulty levels"""
        # Using estimated totals: Easy ~800, Medium ~1700, Hard ~700
        totals = {'easy': 800, 'medium': 1700, 'hard': 700}
        if total_available in totals.values():
            for diff, total in totals.items():
                if total_available == total:
                    return min((solved / total) * 100, 100)
        return min((solved / 100) * 100, 100)  # Fallback calculation
        
    def transform_to_supabase_format(self, leetcode_id, display_name, profile_data):
        """Transform LeetCode data to Supabase schema format"""
        if not profile_data:
            return None
            
        # Calculate skill level
        skill_level = self.calculate_skill_level(profile_data)
        
        # Get heatmap/streak data (mock for now, can be enhanced)
        current_streak = profile_data.get('active_days', 0)
        max_streak = profile_data.get('max_streak', current_streak)
        
        return {
            'leetcode_id': leetcode_id,
            'display_name': display_name,
            'collected_at': datetime.utcnow().isoformat(),
            'username': profile_data.get('username', leetcode_id),
            'real_name': profile_data.get('real_name'),
            'about_me': profile_data.get('about_me'),
            'avatar_url': profile_data.get('avatar_url'),
            'location': profile_data.get('location'),
            'company': profile_data.get('company'),
            'school': profile_data.get('school'),
            'star_rating': profile_data.get('star_rating'),
            'ranking': profile_data.get('ranking'),
            'reputation': profile_data.get('reputation', 0),
            'easy_solved': profile_data.get('easy_solved', 0),
            'medium_solved': profile_data.get('medium_solved', 0),
            'hard_solved': profile_data.get('hard_solved', 0),
            'total_solved': profile_data.get('total_solved', 0),
            'easy_acceptance_rate': profile_data.get('easy_acceptance_rate', 0),
            'medium_acceptance_rate': profile_data.get('medium_acceptance_rate', 0),
            'hard_acceptance_rate': profile_data.get('hard_acceptance_rate', 0),
            'overall_acceptance_rate': profile_data.get('overall_acceptance_rate', 0),
            'language_stats': profile_data.get('language_stats'),
            'skill_level': skill_level,
            'current_streak': current_streak,
            'max_streak': max_streak,
            'total_days_active': profile_data.get('total_days_active', 0),
            'last_7_days_activity': profile_data.get('recent_activity', {}).get('last_7_days', 0),
            'last_30_days_activity': profile_data.get('recent_activity', {}).get('last_30_days', 0),
            'easy_completion': self.calculate_completion_percentage(profile_data.get('easy_solved', 0), 800),
            'medium_completion': self.calculate_completion_percentage(profile_data.get('medium_solved', 0), 1700),
            'hard_completion': self.calculate_completion_percentage(profile_data.get('hard_solved', 0), 700),
            'easy_difficulty_acceptance': profile_data.get('easy_acceptance_rate', 0),
            'medium_difficulty_acceptance': profile_data.get('medium_acceptance_rate', 0),
            'hard_difficulty_acceptance': profile_data.get('hard_acceptance_rate', 0)
        }
    
    async def collect_and_store_user(self, leetcode_id, display_name):
        """Collect data for a single user and store in Supabase"""
        try:
            print(f"🔄 Collecting data for {display_name} ({leetcode_id})...")
            
            # Get profile data from LeetCode
            profile_data = self.api.get_user_profile(leetcode_id)
            
            if not profile_data:
                print(f"❌ No profile data found for {leetcode_id}")
                return False
            
            # Transform to Supabase format
            supabase_data = self.transform_to_supabase_format(leetcode_id, display_name, profile_data)
            
            if not supabase_data:
                print(f"❌ Failed to transform data for {leetcode_id}")
                return False
            
            # Upsert into Supabase (insert or update if exists)
            result = self.supabase.table('user_profiles').upsert(
                supabase_data, 
                on_conflict='leetcode_id'
            ).execute()
            
            if result.data:
                print(f"✅ Successfully stored {display_name} in Supabase")
                return True
            else:
                print(f"❌ Failed to store {display_name} in Supabase")
                return False
                
        except Exception as e:
            print(f"❌ Error processing {display_name}: {str(e)}")
            return False
    
    async def collect_all_users(self, users_list):
        """Collect data for all users and store in Supabase"""
        print(f"🚀 Starting data collection for {len(users_list)} users...")
        
        successful = 0
        failed = 0
        
        for user in users_list:
            try:
                leetcode_id = user.get('leetcode_id')
                display_name = user.get('display_name', leetcode_id)
                
                if await self.collect_and_store_user(leetcode_id, display_name):
                    successful += 1
                else:
                    failed += 1
                    
                # Rate limiting - wait between requests
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"❌ Error with user {user}: {str(e)}")
                failed += 1
        
        print(f"\n📊 Collection Summary:")
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        print(f"📈 Success rate: {(successful / len(users_list)) * 100:.1f}%")
        
        return successful, failed
    
    def get_stored_users(self):
        """Get all users currently stored in Supabase"""
        try:
            result = self.supabase.table('user_profiles').select('*').execute()
            return result.data
        except Exception as e:
            print(f"Error fetching users from Supabase: {e}")
            return []

async def main():
    """Main function to run the data collection"""
    collector = SupabaseLeetCodeCollector()
    
    # Load users list from your existing data
    try:
        with open('users.json', 'r', encoding='utf-8') as f:
            users_list = json.load(f)
    except FileNotFoundError:
        # Fallback to a sample list
        users_list = [
            {"leetcode_id": "Abijith_U", "display_name": "Abijith U"},
            {"leetcode_id": "jack_v14", "display_name": "Jack V14"},
            # Add more users as needed
        ]
    
    print(f"📋 Loaded {len(users_list)} users from users list")
    
    # Collect and store data
    await collector.collect_all_users(users_list)
    
    # Verify stored data
    stored_users = collector.get_stored_users()
    print(f"🔍 Total users in Supabase: {len(stored_users)}")

if __name__ == "__main__":
    asyncio.run(main())
