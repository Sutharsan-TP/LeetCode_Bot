"""
Test script to sync current user analytics to Supabase
"""
import asyncio
import json
from supabase import create_client, Client
from datetime import datetime

# Supabase configuration
SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
SUPABASE_SERVICE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"

async def test_supabase_connection():
    """Test if we can connect to Supabase and insert sample data"""
    try:
        # Initialize Supabase client
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        
        # Test with a simple insert
        test_data = {
            'leetcode_id': 'test_user_123',
            'display_name': 'Test User',
            'collected_at': datetime.utcnow().isoformat(),
            'username': 'test_user_123',
            'total_solved': 100,
            'easy_solved': 60,
            'medium_solved': 30,
            'hard_solved': 10,
            'overall_acceptance_rate': 75.5,
            'easy_acceptance_rate': 80.0,
            'medium_acceptance_rate': 70.0,
            'hard_acceptance_rate': 65.0,
            'skill_level': 'Intermediate',
            'current_streak': 5,
            'max_streak': 15,
            'total_days_active': 50,
            'last_7_days_activity': 3,
            'last_30_days_activity': 12,
            'easy_completion': 7.5,
            'medium_completion': 1.8,
            'hard_completion': 1.4,
            'easy_difficulty_acceptance': 80.0,
            'medium_difficulty_acceptance': 70.0,
            'hard_difficulty_acceptance': 65.0,
            'reputation': 1250
        }
        
        print("🔄 Testing Supabase connection...")
        
        # Insert test data
        result = supabase.table('user_profiles').upsert(
            test_data, 
            on_conflict='leetcode_id'
        ).execute()
        
        if result.data:
            print("✅ Successfully connected and inserted test data!")
            print(f"Inserted data: {result.data}")
            
            # Test retrieval
            retrieve_result = supabase.table('user_profiles').select('*').eq('leetcode_id', 'test_user_123').execute()
            if retrieve_result.data:
                print("✅ Successfully retrieved test data!")
                print(f"Retrieved: {retrieve_result.data[0]['display_name']}")
            
            # Clean up test data
            supabase.table('user_profiles').delete().eq('leetcode_id', 'test_user_123').execute()
            print("🧹 Cleaned up test data")
            
            return True
        else:
            print("❌ Failed to insert test data")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Supabase connection: {str(e)}")
        return False

async def sync_existing_analytics():
    """Sync existing analytics data to Supabase"""
    try:
        # Initialize Supabase client
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        
        # Load existing analytics data
        with open('users_analytics.json', 'r', encoding='utf-8-sig') as f:
            users_data = json.load(f)
        
        print(f"📊 Found {len(users_data)} users in analytics file")
        
        successful = 0
        failed = 0
        
        for user_data in users_data[:5]:  # Test with first 5 users
            try:
                profile = user_data['data']['full_profile']
                difficulty = user_data['data']['difficulty_analysis']
                consistency = user_data['data']['consistency_stats']
                
                supabase_data = {
                    'leetcode_id': user_data['leetcode_id'],
                    'display_name': user_data['display_name'],
                    'collected_at': user_data['collected_at'],
                    'username': profile['username'],
                    'real_name': profile.get('real_name'),
                    'about_me': profile.get('about_me'),
                    'avatar_url': profile.get('avatar_url'),
                    'location': profile.get('location'),
                    'company': profile.get('company'),
                    'school': profile.get('school'),
                    'star_rating': profile.get('star_rating'),
                    'ranking': profile.get('ranking'),
                    'reputation': profile['reputation'],
                    'easy_solved': profile['easy_solved'],
                    'medium_solved': profile['medium_solved'],
                    'hard_solved': profile['hard_solved'],
                    'total_solved': profile['total_solved'],
                    'easy_acceptance_rate': profile['easy_acceptance_rate'],
                    'medium_acceptance_rate': profile['medium_acceptance_rate'],
                    'hard_acceptance_rate': profile['hard_acceptance_rate'],
                    'overall_acceptance_rate': profile['overall_acceptance_rate'],
                    'language_stats': profile.get('language_stats'),
                    'skill_level': difficulty['skill_level'],
                    'current_streak': consistency['current_streak'],
                    'max_streak': consistency['max_streak'],
                    'total_days_active': consistency['total_days_active'],
                    'last_7_days_activity': consistency['recent_activity']['last_7_days'],
                    'last_30_days_activity': consistency['recent_activity']['last_30_days'],
                    'easy_completion': difficulty['difficulty_distribution']['easy']['completion'],
                    'medium_completion': difficulty['difficulty_distribution']['medium']['completion'],
                    'hard_completion': difficulty['difficulty_distribution']['hard']['completion'],
                    'easy_difficulty_acceptance': difficulty['difficulty_distribution']['easy']['acceptance_rate'],
                    'medium_difficulty_acceptance': difficulty['difficulty_distribution']['medium']['acceptance_rate'],
                    'hard_difficulty_acceptance': difficulty['difficulty_distribution']['hard']['acceptance_rate']
                }
                
                result = supabase.table('user_profiles').upsert(
                    supabase_data, 
                    on_conflict='leetcode_id'
                ).execute()
                
                if result.data:
                    successful += 1
                    print(f"✅ Synced {user_data['display_name']}")
                else:
                    failed += 1
                    print(f"❌ Failed to sync {user_data['display_name']}")
                    
            except Exception as e:
                failed += 1
                print(f"❌ Error syncing {user_data['display_name']}: {str(e)}")
        
        print(f"\n📊 Sync Summary:")
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        
        # Verify data in Supabase
        result = supabase.table('user_profiles').select('count', count='exact').execute()
        print(f"🔍 Total users in Supabase: {result.count}")
        
        return successful > 0
        
    except Exception as e:
        print(f"❌ Error syncing analytics: {str(e)}")
        return False

async def main():
    """Main function to test Supabase integration"""
    print("🚀 Testing Supabase Integration...")
    
    # Test connection first
    if await test_supabase_connection():
        print("\n📤 Syncing existing analytics to Supabase...")
        await sync_existing_analytics()
    else:
        print("❌ Connection test failed, skipping data sync")

if __name__ == "__main__":
    asyncio.run(main())
