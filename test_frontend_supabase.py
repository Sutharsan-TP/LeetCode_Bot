"""
Test frontend Supabase integration directly
"""
import asyncio
from supabase import create_client, Client

# Use frontend credentials
SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"

def test_frontend_data_fetch():
    """Test fetching data exactly like the frontend does"""
    try:
        # Initialize Supabase client (same as frontend)
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        
        print("🔄 Testing frontend data fetch...")
        
        # Fetch data exactly like frontend does
        response = supabase.table('user_profiles').select('*').execute()
        
        if response.data:
            print(f"✅ Successfully fetched {len(response.data)} records from Supabase")
            print(f"📊 First record: {response.data[0]['leetcode_id']} - {response.data[0]['display_name']}")
            
            # Check if we have all required fields
            first_record = response.data[0]
            required_fields = ['leetcode_id', 'display_name', 'username', 'total_solved', 'skill_level']
            missing_fields = [field for field in required_fields if field not in first_record or first_record[field] is None]
            
            if missing_fields:
                print(f"⚠️  Missing fields: {missing_fields}")
            else:
                print("✅ All required fields present")
                
            return response.data
        else:
            print("❌ No data returned from Supabase")
            if hasattr(response, 'error') and response.error:
                print(f"Error: {response.error}")
            return None
            
    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        return None

def test_with_limit():
    """Test with limit to see if it's a data size issue"""
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        
        print("\n🔄 Testing with limit(10)...")
        response = supabase.table('user_profiles').select('*').limit(10).execute()
        
        if response.data:
            print(f"✅ Fetched {len(response.data)} records with limit")
            return True
        else:
            print("❌ No data with limit")
            return False
            
    except Exception as e:
        print(f"❌ Error with limit: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Frontend Supabase Integration...")
    
    # Test normal fetch
    data = test_frontend_data_fetch()
    
    # Test with limit
    test_with_limit()
    
    print(f"\n💡 Results:")
    if data and len(data) > 0:
        print(f"  ✅ Supabase is working and has {len(data)} records")
        print(f"  🔄 Frontend should be showing Supabase data")
        print(f"  📝 Check browser console for any errors")
    else:
        print(f"  ❌ Supabase has no data or connection issues")
        print(f"  📝 Frontend will fallback to JSON data")
