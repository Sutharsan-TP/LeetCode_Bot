"""
Simple test to check if user_profiles table exists and create sample data
"""
import json
from supabase import create_client, Client

# Use the same credentials as frontend
SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"

def test_table_access():
    """Test if we can access the user_profiles table"""
    try:
        # Initialize Supabase client
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        
        print("🔄 Testing user_profiles table access...")
        
        # Try to fetch data from user_profiles table
        response = supabase.table('user_profiles').select('*').limit(1).execute()
        
        if response.data is not None:
            print(f"✅ Successfully accessed user_profiles table")
            print(f"📊 Found {len(response.data)} records")
            return True
        else:
            print("❌ No data found or table doesn't exist")
            return False
            
    except Exception as e:
        print(f"❌ Error accessing user_profiles table: {e}")
        return False

def load_and_transform_data():
    """Load existing analytics data and prepare for Supabase"""
    try:
        # Load existing analytics data with proper encoding
        with open('leetcode-analytics-dashboard/public/users_analytics.json', 'r', encoding='utf-8-sig') as f:
            analytics_data = json.load(f)
        
        print(f"📁 Loaded {len(analytics_data)} user records from local JSON")
        
        # Transform data to match Supabase schema
        transformed_data = []
        for i, user in enumerate(analytics_data):
            try:
                profile = user['data']['full_profile']
                difficulty = user['data']['difficulty_analysis']
                consistency = user['data']['consistency_stats']
                
                transformed_user = {
                    'leetcode_id': user['leetcode_id'],
                    'display_name': user['display_name'],
                    'collected_at': user['collected_at'],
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
                    'language_stats': profile.get('language_stats', {}),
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
                transformed_data.append(transformed_user)
            except Exception as e:
                print(f"❌ Error transforming user {i} ({user.get('leetcode_id', 'unknown')}): {e}")
                # Print the structure for debugging
                if 'data' in user:
                    print(f"   Available keys: {list(user['data'].keys())}")
                continue
        
        print(f"✅ Transformed {len(transformed_data)} records for Supabase")
        return transformed_data
        
    except Exception as e:
        print(f"❌ Error loading/transforming data: {e}")
        return []

if __name__ == "__main__":
    print("🚀 Testing Supabase User Profiles Integration...")
    
    # Test table access
    table_exists = test_table_access()
    
    # Load and show data
    transformed_data = load_and_transform_data()
    
    if transformed_data:
        print(f"\n📋 Sample record structure:")
        sample = transformed_data[0]
        for key, value in sample.items():
            print(f"  {key}: {value}")
            
    print(f"\n💡 Next steps:")
    print(f"  1. Create the user_profiles table in Supabase using the SQL schema")
    print(f"  2. Get service role key for data insertion")
    print(f"  3. Insert the {len(transformed_data)} transformed records")
