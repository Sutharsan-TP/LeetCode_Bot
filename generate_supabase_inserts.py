"""
Generate SQL INSERT statements for Supabase user_profiles table
"""
import json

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
                print(f"❌ Skipping user {i} ({user.get('leetcode_id', 'unknown')}): missing {e}")
                continue
        
        print(f"✅ Transformed {len(transformed_data)} records for Supabase")
        return transformed_data
        
    except Exception as e:
        print(f"❌ Error loading/transforming data: {e}")
        return []

def escape_sql_string(value):
    """Escape string values for SQL"""
    if value is None:
        return 'NULL'
    if isinstance(value, str):
        # Escape single quotes and wrap in quotes
        escaped = value.replace("'", "''")
        return f"'{escaped}'"
    if isinstance(value, bool):
        return 'TRUE' if value else 'FALSE'
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, dict):
        # Convert dict to JSON string
        json_str = json.dumps(value).replace("'", "''")
        return f"'{json_str}'"
    return f"'{str(value)}'"

def generate_insert_statements(data):
    """Generate SQL INSERT statements"""
    
    columns = [
        'leetcode_id', 'display_name', 'collected_at', 'username', 'real_name', 
        'about_me', 'avatar_url', 'location', 'company', 'school', 'star_rating', 
        'ranking', 'reputation', 'easy_solved', 'medium_solved', 'hard_solved', 
        'total_solved', 'easy_acceptance_rate', 'medium_acceptance_rate', 
        'hard_acceptance_rate', 'overall_acceptance_rate', 'language_stats', 
        'skill_level', 'current_streak', 'max_streak', 'total_days_active', 
        'last_7_days_activity', 'last_30_days_activity', 'easy_completion', 
        'medium_completion', 'hard_completion', 'easy_difficulty_acceptance', 
        'medium_difficulty_acceptance', 'hard_difficulty_acceptance'
    ]
    
    sql_statements = []
    
    # Add header comment
    sql_statements.append("-- Generated INSERT statements for user_profiles table")
    sql_statements.append("-- Run these in Supabase SQL Editor")
    sql_statements.append("")
    
    for user in data:
        values = []
        for col in columns:
            values.append(escape_sql_string(user.get(col)))
        
        values_str = ', '.join(values)
        sql = f"INSERT INTO user_profiles ({', '.join(columns)}) VALUES ({values_str});"
        sql_statements.append(sql)
    
    return sql_statements

if __name__ == "__main__":
    print("🚀 Generating SQL INSERT statements for Supabase...")
    
    # Load and transform data
    transformed_data = load_and_transform_data()
    
    if not transformed_data:
        print("❌ No data to process")
        exit(1)
    
    # Generate SQL statements
    sql_statements = generate_insert_statements(transformed_data)
    
    # Write to file
    with open('supabase_insert_statements.sql', 'w', encoding='utf-8') as f:
        f.write('\n'.join(sql_statements))
    
    print(f"✅ Generated {len(transformed_data)} INSERT statements")
    print(f"📁 Saved to: supabase_insert_statements.sql")
    print(f"\n💡 Next steps:")
    print(f"  1. Open Supabase Dashboard → SQL Editor")
    print(f"  2. Copy and paste the content from supabase_insert_statements.sql")
    print(f"  3. Execute the SQL statements")
    print(f"  4. Refresh the frontend to see live data from Supabase!")
