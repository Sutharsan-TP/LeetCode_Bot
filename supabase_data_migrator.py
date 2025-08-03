import asyncio
import json
from supabase import create_client, Client
from datetime import datetime

# Your Supabase credentials
SUPABASE_URL = "https://sfezqkprdmhthmryuenw.supabase.co"
SUPABASE_SERVICE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNmZXpxa3ByZG1odGhtcnl1ZW53Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTczNTM3OTM1NCwiZXhwIjoyMDUwOTU1MzU0fQ.HmAoJw-vgkGUzlHd6zLLNbQvZl7A-g5NjKwrQLYHOcY"

def transform_user_data(user_data):
    """Transform the existing JSON structure to match the Supabase schema"""
    profile = user_data['data']['full_profile']
    difficulty = user_data['data']['difficulty_analysis']
    consistency = user_data['data']['consistency_stats']
    
    return {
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

async def migrate_users_to_supabase():
    """Migrate all users from JSON to Supabase using service role key"""
    
    # Initialize Supabase client with service role key (bypasses RLS)
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
    
    # Load JSON data
    with open('users_analytics.json', 'r', encoding='utf-8-sig') as f:
        users_data = json.load(f)
    
    print(f"Loaded {len(users_data)} users from JSON file")
    
    # Clear existing data
    try:
        result = supabase.table('user_profiles').delete().neq('id', '00000000-0000-0000-0000-000000000000').execute()
        print("Cleared existing user data")
    except Exception as e:
        print(f"Note: Could not clear existing data: {e}")
    
    # Transform and insert data
    successful_inserts = 0
    failed_inserts = 0
    
    for user_data in users_data:
        try:
            # Transform the data
            transformed_user = transform_user_data(user_data)
            
            # Insert into Supabase
            result = supabase.table('user_profiles').insert(transformed_user).execute()
            
            if result.data:
                successful_inserts += 1
                print(f"✅ Successfully inserted {transformed_user['display_name']} ({transformed_user['leetcode_id']})")
            else:
                failed_inserts += 1
                print(f"❌ Failed to insert {user_data['display_name']}: No data returned")
                
        except Exception as e:
            failed_inserts += 1
            print(f"❌ Failed to insert {user_data['display_name']}: {str(e)}")
    
    print(f"\n📊 Migration Summary:")
    print(f"✅ Successful inserts: {successful_inserts}")
    print(f"❌ Failed inserts: {failed_inserts}")
    print(f"📈 Success rate: {(successful_inserts / len(users_data)) * 100:.1f}%")
    
    # Verify the data
    try:
        result = supabase.table('user_profiles').select('count', count='exact').execute()
        print(f"🔍 Total users in database: {result.count}")
    except Exception as e:
        print(f"Could not verify data: {e}")

if __name__ == "__main__":
    asyncio.run(migrate_users_to_supabase())
