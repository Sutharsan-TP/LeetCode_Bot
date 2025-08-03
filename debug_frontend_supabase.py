"""
Direct test using exactly the same setup as frontend
"""
import os
import sys
from supabase import create_client, Client

# Exactly the same credentials as frontend
SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"

def test_exact_frontend_behavior():
    """Test with exact same behavior as frontend"""
    print("🔄 Testing with exact frontend configuration...")
    
    try:
        # Create client exactly like frontend
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        print("✅ Supabase client created successfully")
        
        # Test the exact query from frontend
        print("🔄 Executing exact frontend query...")
        response = supabase.table('user_profiles').select('*').order('total_solved', desc=True).execute()
        
        print(f"📊 Raw response object type: {type(response)}")
        print(f"📊 Response attributes: {dir(response)}")
        
        if hasattr(response, 'data'):
            print(f"✅ Response has data attribute: {response.data is not None}")
            if response.data:
                print(f"📊 Data length: {len(response.data)}")
                print(f"📊 First record keys: {list(response.data[0].keys())}")
                print(f"📊 Sample record: {response.data[0]['leetcode_id']} - {response.data[0]['display_name']}")
            else:
                print("❌ Data is None or empty")
        
        if hasattr(response, 'error'):
            print(f"⚠️  Response error: {response.error}")
            
        if hasattr(response, 'count'):
            print(f"📊 Response count: {response.count}")
            
        return response.data
        
    except Exception as e:
        print(f"❌ Exception during test: {e}")
        print(f"❌ Exception type: {type(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_simple_select():
    """Test with simplest possible query"""
    print("\n🔄 Testing simple select without ordering...")
    
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        
        # Simplest possible query
        response = supabase.table('user_profiles').select('leetcode_id, display_name, total_solved').limit(5).execute()
        
        print(f"📊 Simple query result: {response.data}")
        return response.data
        
    except Exception as e:
        print(f"❌ Simple query failed: {e}")
        return None

def test_table_access():
    """Test if table exists and is accessible"""
    print("\n🔄 Testing table access...")
    
    try:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        
        # Test table existence
        response = supabase.table('user_profiles').select('count').execute()
        print(f"📊 Table access test: {response}")
        
    except Exception as e:
        print(f"❌ Table access failed: {e}")

if __name__ == "__main__":
    print("🚀 Direct Frontend Behavior Test")
    print("=" * 50)
    
    # Test 1: Exact frontend behavior
    data = test_exact_frontend_behavior()
    
    # Test 2: Simple select
    simple_data = test_simple_select()
    
    # Test 3: Table access
    test_table_access()
    
    print("\n" + "=" * 50)
    print("💡 Results Summary:")
    if data and len(data) > 0:
        print(f"  ✅ Main test: {len(data)} records fetched successfully")
    else:
        print(f"  ❌ Main test: No data returned")
        
    if simple_data:
        print(f"  ✅ Simple test: {len(simple_data)} records fetched")
    else:
        print(f"  ❌ Simple test: Failed")
        
    print(f"\n🔧 Next Steps:")
    print(f"  1. If no data: Run fix_supabase_rls.sql in Supabase SQL Editor")
    print(f"  2. Check RLS policies in Supabase Dashboard")
    print(f"  3. Verify anonymous access is enabled")
