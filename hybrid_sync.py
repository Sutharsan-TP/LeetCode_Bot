"""
Hybrid Data Sync Script
This script syncs data from Supabase to local JSON files to work around Next.js networking issues
Run this periodically to keep frontend data updated
"""
import json
import asyncio
from supabase import create_client, Client
from datetime import datetime

# Supabase credentials
SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"

async def sync_supabase_to_json():
    """Sync data from Supabase to local JSON files"""
    try:
        print("🔄 Starting Supabase to JSON sync...")
        
        # Initialize Supabase client
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        
        # Fetch all users from Supabase
        response = supabase.table('user_profiles').select('*').execute()
        
        if not response.data:
            print("❌ No data found in Supabase")
            return False
        
        users_data = response.data
        print(f"✅ Fetched {len(users_data)} users from Supabase")
        
        # Transform Supabase data to match frontend format
        transformed_users = []
        for user in users_data:
            transformed_user = {
                "leetcode_id": user["leetcode_id"],
                "display_name": user["display_name"],
                "collected_at": user["collected_at"],
                "data": {
                    "full_profile": {
                        "username": user["username"],
                        "real_name": user.get("real_name"),
                        "about_me": user.get("about_me", ""),
                        "avatar_url": user.get("avatar_url"),
                        "location": user.get("location"),
                        "company": user.get("company"),
                        "school": user.get("school"),
                        "star_rating": user.get("star_rating"),
                        "ranking": user.get("ranking"),
                        "reputation": user.get("reputation", 0),
                        "easy_solved": user.get("easy_solved", 0),
                        "medium_solved": user.get("medium_solved", 0),
                        "hard_solved": user.get("hard_solved", 0),
                        "total_solved": user.get("total_solved", 0),
                        "easy_acceptance_rate": user.get("easy_acceptance_rate", 0),
                        "medium_acceptance_rate": user.get("medium_acceptance_rate", 0),
                        "hard_acceptance_rate": user.get("hard_acceptance_rate", 0),
                        "overall_acceptance_rate": user.get("overall_acceptance_rate", 0),
                        "language_stats": user.get("language_stats", {})
                    },
                    "difficulty_analysis": {
                        "skill_level": user.get("skill_level", "Beginner"),
                        "difficulty_distribution": {
                            "easy": {
                                "completion": user.get("easy_completion", 0),
                                "acceptance_rate": user.get("easy_difficulty_acceptance", 0)
                            },
                            "medium": {
                                "completion": user.get("medium_completion", 0),
                                "acceptance_rate": user.get("medium_difficulty_acceptance", 0)
                            },
                            "hard": {
                                "completion": user.get("hard_completion", 0),
                                "acceptance_rate": user.get("hard_difficulty_acceptance", 0)
                            }
                        }
                    },
                    "consistency_stats": {
                        "current_streak": user.get("current_streak", 0),
                        "max_streak": user.get("max_streak", 0),
                        "total_days_active": user.get("total_days_active", 0),
                        "recent_activity": {
                            "last_7_days": user.get("last_7_days_activity", 0),
                            "last_30_days": user.get("last_30_days_activity", 0)
                        }
                    }
                }
            }
            transformed_users.append(transformed_user)
        
        # Save to frontend JSON file
        frontend_file = "leetcode-analytics-dashboard/public/users_analytics.json"
        with open(frontend_file, 'w', encoding='utf-8') as f:
            json.dump(transformed_users, f, indent=2, ensure_ascii=False)
        
        # Also save to main directory
        main_file = "users_analytics.json"
        with open(main_file, 'w', encoding='utf-8') as f:
            json.dump(transformed_users, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Synced {len(transformed_users)} users to JSON files")
        print(f"📁 Updated: {frontend_file}")
        print(f"📁 Updated: {main_file}")
        
        # Add sync timestamp
        sync_info = {
            "last_sync": datetime.now().isoformat(),
            "source": "supabase",
            "records_count": len(transformed_users),
            "status": "success"
        }
        
        with open("sync_status.json", 'w') as f:
            json.dump(sync_info, f, indent=2)
        
        print(f"🕒 Sync completed at {sync_info['last_sync']}")
        return True
        
    except Exception as e:
        print(f"❌ Error during sync: {e}")
        
        # Save error status
        error_info = {
            "last_sync_attempt": datetime.now().isoformat(),
            "source": "supabase",
            "status": "error",
            "error": str(e)
        }
        
        with open("sync_status.json", 'w') as f:
            json.dump(error_info, f, indent=2)
        
        return False

async def main():
    print("🚀 Hybrid Data Sync - Supabase to JSON")
    print("=" * 50)
    
    success = await sync_supabase_to_json()
    
    if success:
        print("\n✅ Sync completed successfully!")
        print("🔄 Frontend will now show latest data from Supabase")
        print("💡 Run this script periodically to keep data updated")
    else:
        print("\n❌ Sync failed")
        print("📋 Check sync_status.json for error details")

if __name__ == "__main__":
    asyncio.run(main())
