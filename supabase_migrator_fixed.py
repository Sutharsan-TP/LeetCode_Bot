import json
import asyncio
import os
from datetime import datetime, date
from supabase import create_client, Client
from typing import Dict, List, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SupabaseDataMigrator:
    def __init__(self, supabase_url: str, supabase_key: str):
        """Initialize Supabase client"""
        self.supabase: Client = create_client(supabase_url, supabase_key)
        
    def load_users_data(self, data_directory: str = "frontend_data") -> List[Dict]:
        """Load all user data from JSON files"""
        users_data = []
        
        # Load individual user files
        for filename in os.listdir(data_directory):
            if filename.endswith('.json') and filename not in ['summary.json', 'all_users_data.json']:
                file_path = os.path.join(data_directory, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        user_data = json.load(f)
                        users_data.append(user_data)
                        logger.info(f"Loaded data for user: {user_data.get('leetcode_id', 'Unknown')}")
                except Exception as e:
                    logger.error(f"Error loading {filename}: {str(e)}")
        
        logger.info(f"Total users loaded: {len(users_data)}")
        return users_data
    
    def disable_rls_temporarily(self):
        """Disable RLS for data insertion - use service role key for this"""
        try:
            # Note: This requires service role key, not anon key
            logger.info("Note: Using anon key - RLS policies will be applied")
            logger.info("For bulk import, consider using service role key temporarily")
        except Exception as e:
            logger.warning(f"Could not modify RLS: {str(e)}")
    
    async def migrate_users_batch(self, users_data: List[Dict]) -> Dict[str, str]:
        """Migrate users in batches to avoid RLS issues"""
        user_id_mapping = {}
        batch_size = 10
        
        for i in range(0, len(users_data), batch_size):
            batch = users_data[i:i + batch_size]
            batch_records = []
            
            for user_data in batch:
                try:
                    profile = user_data.get('data', {}).get('full_profile', {})
                    
                    # Clean up None values
                    user_record = {
                        'leetcode_id': user_data['leetcode_id'],
                        'display_name': user_data['display_name'],
                        'real_name': profile.get('real_name') or None,
                        'username': profile.get('username') or None,
                        'about_me': profile.get('about_me') or None,
                        'avatar_url': profile.get('avatar_url') or None,
                        'location': profile.get('location') or None,
                        'country': profile.get('country') or None,
                        'company': profile.get('company') or None,
                        'school': profile.get('school') or None,
                        'github_url': profile.get('github_url') or None,
                        'twitter_url': profile.get('twitter_url') or None,
                        'linkedin_url': profile.get('linkedin_url') or None,
                        'star_rating': profile.get('star_rating'),
                        'ranking': profile.get('ranking'),
                        'reputation': profile.get('reputation') or 0
                    }
                    
                    # Remove None values to avoid constraint issues
                    user_record = {k: v for k, v in user_record.items() if v is not None}
                    batch_records.append(user_record)
                    
                except Exception as e:
                    logger.error(f"Error preparing user {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
            
            if batch_records:
                try:
                    # Try direct insert first
                    result = self.supabase.table('users').insert(batch_records).execute()
                    
                    if result.data:
                        for record in result.data:
                            user_id_mapping[record['leetcode_id']] = record['id']
                            logger.info(f"✅ Migrated user: {record['leetcode_id']}")
                    
                except Exception as e:
                    logger.warning(f"Batch insert failed, trying individual inserts: {str(e)}")
                    
                    # Fall back to individual inserts
                    for user_record in batch_records:
                        try:
                            result = self.supabase.table('users').insert(user_record).execute()
                            if result.data:
                                record = result.data[0]
                                user_id_mapping[record['leetcode_id']] = record['id']
                                logger.info(f"✅ Migrated user: {record['leetcode_id']}")
                        except Exception as e2:
                            logger.error(f"❌ Failed to migrate user {user_record.get('leetcode_id', 'Unknown')}: {str(e2)}")
        
        return user_id_mapping
    
    async def migrate_remaining_data(self, users_data: List[Dict], user_id_mapping: Dict[str, str]):
        """Migrate all other data types"""
        
        # Migrate statistics
        logger.info("📊 Migrating user statistics...")
        stats_records = []
        for user_data in users_data:
            leetcode_id = user_data['leetcode_id']
            user_id = user_id_mapping.get(leetcode_id)
            
            if not user_id:
                continue
                
            profile = user_data.get('data', {}).get('full_profile', {})
            
            stats_record = {
                'user_id': user_id,
                'easy_solved': profile.get('easy_solved', 0),
                'medium_solved': profile.get('medium_solved', 0),
                'hard_solved': profile.get('hard_solved', 0),
                'total_solved': profile.get('total_solved', 0),
                'easy_submissions': profile.get('easy_submissions', 0),
                'medium_submissions': profile.get('medium_submissions', 0),
                'hard_submissions': profile.get('hard_submissions', 0),
                'total_submissions': profile.get('total_submissions', 0),
                'easy_acceptance_rate': profile.get('easy_acceptance_rate', 0),
                'medium_acceptance_rate': profile.get('medium_acceptance_rate', 0),
                'hard_acceptance_rate': profile.get('hard_acceptance_rate', 0),
                'overall_acceptance_rate': profile.get('overall_acceptance_rate', 0),
                'easy_completion_rate': profile.get('easy_completion_rate', 0),
                'medium_completion_rate': profile.get('medium_completion_rate', 0),
                'hard_completion_rate': profile.get('hard_completion_rate', 0),
                'easy_total': profile.get('easy_total', 0),
                'medium_total': profile.get('medium_total', 0),
                'hard_total': profile.get('hard_total', 0),
                'total_available': profile.get('total_available', 0),
                'collected_at': user_data.get('collected_at')
            }
            stats_records.append(stats_record)
        
        if stats_records:
            try:
                self.supabase.table('user_statistics').insert(stats_records).execute()
                logger.info(f"✅ Migrated {len(stats_records)} user statistics")
            except Exception as e:
                logger.error(f"❌ Failed to migrate statistics: {str(e)}")
        
        # Migrate skill analysis
        logger.info("🎯 Migrating skill analysis...")
        skill_records = []
        for user_data in users_data:
            leetcode_id = user_data['leetcode_id']
            user_id = user_id_mapping.get(leetcode_id)
            
            if not user_id:
                continue
                
            analysis = user_data.get('data', {}).get('difficulty_analysis', {})
            if not analysis:
                continue
                
            strengths = analysis.get('strengths', {})
            recommendations = analysis.get('recommendations', {})
            
            skill_record = {
                'user_id': user_id,
                'skill_level': analysis.get('skill_level', 'Beginner'),
                'strengths': strengths.get('strengths', []),
                'areas_to_improve': strengths.get('areas_to_improve', []),
                'focus_areas': recommendations.get('focus_areas', []),
                'goal': recommendations.get('goal', '')
            }
            skill_records.append(skill_record)
        
        if skill_records:
            try:
                self.supabase.table('skill_analysis').insert(skill_records).execute()
                logger.info(f"✅ Migrated {len(skill_records)} skill analyses")
            except Exception as e:
                logger.error(f"❌ Failed to migrate skill analysis: {str(e)}")
    
    async def run_migration_with_fallback(self, data_directory: str = "frontend_data"):
        """Run migration with fallback strategies"""
        logger.info("🚀 Starting Supabase data migration...")
        
        # Load data
        users_data = self.load_users_data(data_directory)
        
        if not users_data:
            logger.error("❌ No user data found!")
            return
        
        # Check if we can disable RLS temporarily
        self.disable_rls_temporarily()
        
        # Migrate users with batch processing
        logger.info("📁 Migrating users with batch processing...")
        user_id_mapping = await self.migrate_users_batch(users_data)
        
        if not user_id_mapping:
            logger.error("❌ No users were successfully migrated!")
            logger.info("💡 Possible solutions:")
            logger.info("   1. Use service role key instead of anon key")
            logger.info("   2. Temporarily disable RLS in Supabase dashboard")
            logger.info("   3. Modify RLS policies to allow inserts")
            return
        
        # Migrate remaining data
        await self.migrate_remaining_data(users_data, user_id_mapping)
        
        logger.info("🎉 Migration completed!")
        logger.info(f"✅ Successfully migrated {len(user_id_mapping)} users")

async def main():
    """Main function with your credentials"""
    
    # Using your Supabase credentials
    SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
    SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"
    
    # Initialize migrator
    migrator = SupabaseDataMigrator(SUPABASE_URL, SUPABASE_KEY)
    
    # Run migration
    await migrator.run_migration_with_fallback()

if __name__ == "__main__":
    asyncio.run(main())
