"""
Test Discord bot Supabase sync functionality
"""
import asyncio
from supabase import create_client, Client

# Use correct credentials
SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"

async def test_discord_bot_sync():
    """Test if Discord bot can insert/update data"""
    try:
        # Initialize Supabase client
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        
        # Test data for a sample user
        test_data = {
            'leetcode_id': 'test_user_12345',
            'display_name': 'Test User',
            'username': 'test_user_12345',
            'collected_at': '2025-08-02T12:00:00.000000',
            'total_solved': 100,
            'easy_solved': 50,
            'medium_solved': 30,
            'hard_solved': 20,
            'skill_level': 'Intermediate',
            'overall_acceptance_rate': 75.5,
            'easy_acceptance_rate': 80.0,
            'medium_acceptance_rate': 70.0,
            'hard_acceptance_rate': 60.0,
            'reputation': 10,
            'current_streak': 5,
            'max_streak': 15,
            'total_days_active': 100,
            'last_7_days_activity': 5,
            'last_30_days_activity': 20,
            'easy_completion': 50.0,
            'medium_completion': 15.0,
            'hard_completion': 2.5,
            'easy_difficulty_acceptance': 80.0,
            'medium_difficulty_acceptance': 70.0,
            'hard_difficulty_acceptance': 60.0
        }
        
        print("🔄 Testing Discord bot data sync...")
        
        # Test upsert (insert or update)
        result = supabase.table('user_profiles').upsert(
            test_data, 
            on_conflict='leetcode_id'
        ).execute()
        
        if result.data:
            print(f"✅ Successfully synced test user to Supabase")
            print(f"📊 Inserted/Updated: {result.data[0]['display_name']}")
            
            # Clean up test data
            delete_result = supabase.table('user_profiles').delete().eq('leetcode_id', 'test_user_12345').execute()
            print(f"🧹 Cleaned up test data")
            
            return True
        else:
            print(f"❌ Failed to sync test user")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Discord bot sync: {e}")
        return False

async def main():
    print("🚀 Testing Discord Bot Supabase Sync...")
    success = await test_discord_bot_sync()
    
    if success:
        print(f"\n✅ Discord bot sync functionality is working!")
        print(f"🔄 Bot can now automatically sync LeetCode profiles to Supabase")
    else:
        print(f"\n❌ Discord bot sync has issues")
        print(f"🔧 Check RLS policies and credentials")

if __name__ == "__main__":
    asyncio.run(main())
