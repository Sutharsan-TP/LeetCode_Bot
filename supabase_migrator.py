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
    
    async def migrate_users(self, users_data: List[Dict]) -> Dict[str, str]:
        """Migrate user basic information"""
        user_id_mapping = {}
        
        for user_data in users_data:
            try:
                profile = user_data.get('data', {}).get('full_profile', {})
                
                user_record = {
                    'leetcode_id': user_data['leetcode_id'],
                    'display_name': user_data['display_name'],
                    'real_name': profile.get('real_name'),
                    'username': profile.get('username'),
                    'about_me': profile.get('about_me'),
                    'avatar_url': profile.get('avatar_url'),
                    'location': profile.get('location'),
                    'country': profile.get('country'),
                    'company': profile.get('company'),
                    'school': profile.get('school'),
                    'github_url': profile.get('github_url'),
                    'twitter_url': profile.get('twitter_url'),
                    'linkedin_url': profile.get('linkedin_url'),
                    'star_rating': profile.get('star_rating'),
                    'ranking': profile.get('ranking'),
                    'reputation': profile.get('reputation', 0)
                }
                
                # Insert user
                result = self.supabase.table('users').upsert(user_record, on_conflict='leetcode_id').execute()
                
                if result.data:
                    user_id = result.data[0]['id']
                    user_id_mapping[user_data['leetcode_id']] = user_id
                    logger.info(f"✅ Migrated user: {user_data['leetcode_id']}")
                
            except Exception as e:
                logger.error(f"❌ Error migrating user {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
        
        return user_id_mapping
    
    async def migrate_user_statistics(self, users_data: List[Dict], user_id_mapping: Dict[str, str]):
        """Migrate user statistics"""
        for user_data in users_data:
            try:
                leetcode_id = user_data['leetcode_id']
                user_id = user_id_mapping.get(leetcode_id)
                
                if not user_id:
                    logger.warning(f"No user ID found for {leetcode_id}")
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
                
                self.supabase.table('user_statistics').upsert(stats_record, on_conflict='user_id').execute()
                logger.info(f"✅ Migrated statistics for: {leetcode_id}")
                
            except Exception as e:
                logger.error(f"❌ Error migrating statistics for {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
    
    async def migrate_skill_analysis(self, users_data: List[Dict], user_id_mapping: Dict[str, str]):
        """Migrate skill analysis data"""
        for user_data in users_data:
            try:
                leetcode_id = user_data['leetcode_id']
                user_id = user_id_mapping.get(leetcode_id)
                
                if not user_id:
                    continue
                
                analysis = user_data.get('data', {}).get('difficulty_analysis', {})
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
                
                self.supabase.table('skill_analysis').upsert(skill_record, on_conflict='user_id').execute()
                logger.info(f"✅ Migrated skill analysis for: {leetcode_id}")
                
            except Exception as e:
                logger.error(f"❌ Error migrating skill analysis for {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
    
    async def migrate_language_statistics(self, users_data: List[Dict], user_id_mapping: Dict[str, str]):
        """Migrate programming language statistics"""
        for user_data in users_data:
            try:
                leetcode_id = user_data['leetcode_id']
                user_id = user_id_mapping.get(leetcode_id)
                
                if not user_id:
                    continue
                
                profile = user_data.get('data', {}).get('full_profile', {})
                language_stats = profile.get('language_stats', {})
                
                if not language_stats:
                    continue
                
                # Calculate total for percentage
                total_problems = sum(language_stats.values())
                
                for language, count in language_stats.items():
                    percentage = (count / total_problems * 100) if total_problems > 0 else 0
                    
                    lang_record = {
                        'user_id': user_id,
                        'language': language,
                        'problem_count': count,
                        'percentage': round(percentage, 2)
                    }
                    
                    self.supabase.table('language_statistics').upsert(
                        lang_record, 
                        on_conflict='user_id,language'
                    ).execute()
                
                logger.info(f"✅ Migrated language stats for: {leetcode_id}")
                
            except Exception as e:
                logger.error(f"❌ Error migrating language stats for {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
    
    async def migrate_activity_heatmap(self, users_data: List[Dict], user_id_mapping: Dict[str, str]):
        """Migrate activity heatmap data"""
        for user_data in users_data:
            try:
                leetcode_id = user_data['leetcode_id']
                user_id = user_id_mapping.get(leetcode_id)
                
                if not user_id:
                    continue
                
                heatmap = user_data.get('data', {}).get('heatmap', {})
                
                if not heatmap:
                    continue
                
                # Batch insert heatmap data
                heatmap_records = []
                for date_str, submission_count in heatmap.items():
                    try:
                        activity_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                        heatmap_records.append({
                            'user_id': user_id,
                            'activity_date': activity_date.isoformat(),
                            'submission_count': submission_count
                        })
                    except ValueError:
                        logger.warning(f"Invalid date format: {date_str}")
                
                # Insert in batches of 100
                batch_size = 100
                for i in range(0, len(heatmap_records), batch_size):
                    batch = heatmap_records[i:i + batch_size]
                    self.supabase.table('activity_heatmap').upsert(
                        batch, 
                        on_conflict='user_id,activity_date'
                    ).execute()
                
                logger.info(f"✅ Migrated {len(heatmap_records)} activity records for: {leetcode_id}")
                
            except Exception as e:
                logger.error(f"❌ Error migrating activity heatmap for {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
    
    async def migrate_consistency_statistics(self, users_data: List[Dict], user_id_mapping: Dict[str, str]):
        """Migrate consistency statistics"""
        for user_data in users_data:
            try:
                leetcode_id = user_data['leetcode_id']
                user_id = user_id_mapping.get(leetcode_id)
                
                if not user_id:
                    continue
                
                consistency = user_data.get('data', {}).get('consistency_stats', {})
                recent_activity = consistency.get('recent_activity', {})
                
                consistency_record = {
                    'user_id': user_id,
                    'total_days_active': consistency.get('total_days_active', 0),
                    'total_submissions': consistency.get('total_submissions', 0),
                    'current_streak': consistency.get('current_streak', 0),
                    'max_streak': consistency.get('max_streak', 0),
                    'last_7_days': recent_activity.get('last_7_days', 0),
                    'last_30_days': recent_activity.get('last_30_days', 0),
                    'consistency_score': consistency.get('consistency_score', 0),
                    'avg_submissions_per_day': consistency.get('avg_submissions_per_active_day', 0)
                }
                
                self.supabase.table('consistency_statistics').upsert(
                    consistency_record, 
                    on_conflict='user_id'
                ).execute()
                
                logger.info(f"✅ Migrated consistency stats for: {leetcode_id}")
                
            except Exception as e:
                logger.error(f"❌ Error migrating consistency stats for {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
    
    async def migrate_badges(self, users_data: List[Dict], user_id_mapping: Dict[str, str]):
        """Migrate user badges"""
        for user_data in users_data:
            try:
                leetcode_id = user_data['leetcode_id']
                user_id = user_id_mapping.get(leetcode_id)
                
                if not user_id:
                    continue
                
                profile = user_data.get('data', {}).get('full_profile', {})
                badges = profile.get('badges', [])
                
                if not badges:
                    continue
                
                badge_records = []
                for badge in badges:
                    creation_date = badge.get('creation_date')
                    if creation_date:
                        try:
                            creation_date = datetime.strptime(creation_date, '%Y-%m-%d').date().isoformat()
                        except ValueError:
                            creation_date = None
                    
                    badge_records.append({
                        'user_id': user_id,
                        'badge_name': badge.get('name', ''),
                        'badge_icon': badge.get('icon', ''),
                        'creation_date': creation_date
                    })
                
                if badge_records:
                    self.supabase.table('user_badges').insert(badge_records).execute()
                    logger.info(f"✅ Migrated {len(badge_records)} badges for: {leetcode_id}")
                
            except Exception as e:
                logger.error(f"❌ Error migrating badges for {user_data.get('leetcode_id', 'Unknown')}: {str(e)}")
    
    async def run_full_migration(self, data_directory: str = "frontend_data"):
        """Run complete data migration"""
        logger.info("🚀 Starting full data migration to Supabase...")
        
        # Load data
        users_data = self.load_users_data(data_directory)
        
        if not users_data:
            logger.error("❌ No user data found!")
            return
        
        # Step 1: Migrate users (must be first)
        logger.info("📁 Step 1: Migrating users...")
        user_id_mapping = await self.migrate_users(users_data)
        
        # Step 2: Migrate user statistics
        logger.info("📊 Step 2: Migrating user statistics...")
        await self.migrate_user_statistics(users_data, user_id_mapping)
        
        # Step 3: Migrate skill analysis
        logger.info("🎯 Step 3: Migrating skill analysis...")
        await self.migrate_skill_analysis(users_data, user_id_mapping)
        
        # Step 4: Migrate language statistics
        logger.info("💻 Step 4: Migrating language statistics...")
        await self.migrate_language_statistics(users_data, user_id_mapping)
        
        # Step 5: Migrate activity heatmap
        logger.info("📅 Step 5: Migrating activity heatmap...")
        await self.migrate_activity_heatmap(users_data, user_id_mapping)
        
        # Step 6: Migrate consistency statistics
        logger.info("⚡ Step 6: Migrating consistency statistics...")
        await self.migrate_consistency_statistics(users_data, user_id_mapping)
        
        # Step 7: Migrate badges
        logger.info("🏆 Step 7: Migrating badges...")
        await self.migrate_badges(users_data, user_id_mapping)
        
        logger.info("🎉 Migration completed successfully!")
        logger.info(f"✅ Total users migrated: {len(user_id_mapping)}")

async def main():
    """Main function to run the migration"""
    
    # Configuration - Using your Supabase credentials
    SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
    SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"
    
    # Initialize migrator
    migrator = SupabaseDataMigrator(SUPABASE_URL, SUPABASE_KEY)
    
    # Run migration
    await migrator.run_full_migration()

if __name__ == "__main__":
    # Install required dependencies first:
    # pip install supabase
    
    asyncio.run(main())
