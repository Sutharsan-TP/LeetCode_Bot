"""
Data collector script to gather LeetCode analytics for all users in users.json
This script will collect .da, .consistency_stats, .heatmap, and .fp data for frontend display
"""

import json
import asyncio
import aiofiles
from datetime import datetime
from leetcode_api import leetcode_api
from database import LeetCodeAPI
import os

class DataCollector:
    def __init__(self):
        self.users_file = "users.json"
        self.output_dir = "frontend_data"
        self.ensure_output_dir()
    
    def ensure_output_dir(self):
        """Create output directory if it doesn't exist"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    async def load_users(self):
        """Load users from users.json"""
        try:
            async with aiofiles.open(self.users_file, 'r') as f:
                content = await f.read()
                return json.loads(content)
        except Exception as e:
            print(f"❌ Error loading users: {e}")
            return []
    
    async def collect_user_data(self, user):
        """Collect all analytics data for a single user"""
        leetcode_id = user["leetcode_id"]
        display_name = user["display_name"]
        
        print(f"🔍 Collecting data for {display_name} ({leetcode_id})...")
        
        user_data = {
            "leetcode_id": leetcode_id,
            "display_name": display_name,
            "collected_at": datetime.now().isoformat(),
            "data": {}
        }
        
        try:
            # 1. Full Profile Data (.fp)
            print(f"  📋 Getting comprehensive profile...")
            profile_data = await leetcode_api.get_comprehensive_profile(leetcode_id)
            user_data["data"]["full_profile"] = profile_data
            
            # 2. Difficulty Analysis (.da)
            if profile_data:
                print(f"  📊 Analyzing difficulty progression...")
                da_data = await self.get_difficulty_analysis(profile_data)
                user_data["data"]["difficulty_analysis"] = da_data
            
            # 3. Heatmap Data (.heatmap)
            print(f"  🔥 Getting submission calendar...")
            heatmap_data = await LeetCodeAPI.fetch_user_submission_calendar(leetcode_id)
            user_data["data"]["heatmap"] = heatmap_data
            
            # 4. Consistency Stats (.consistency_stats)
            print(f"  📈 Calculating consistency stats...")
            consistency_data = await self.get_consistency_stats(leetcode_id, heatmap_data)
            user_data["data"]["consistency_stats"] = consistency_data
            
            # 5. Recent Activity (bonus)
            print(f"  🎯 Getting recent submissions...")
            recent_data = await leetcode_api.get_recent_ac_submissions(leetcode_id, 10)
            user_data["data"]["recent_submissions"] = recent_data
            
            print(f"  ✅ Successfully collected data for {display_name}")
            
        except Exception as e:
            print(f"  ❌ Error collecting data for {display_name}: {e}")
            user_data["error"] = str(e)
        
        return user_data
    
    async def get_difficulty_analysis(self, profile_data):
        """Generate difficulty analysis data"""
        if not profile_data:
            return None
        
        easy_solved = profile_data.get('easy_solved', 0)
        medium_solved = profile_data.get('medium_solved', 0)
        hard_solved = profile_data.get('hard_solved', 0)
        total_solved = profile_data.get('total_solved', 0)
        
        easy_total = profile_data.get('easy_total', 0)
        medium_total = profile_data.get('medium_total', 0)
        hard_total = profile_data.get('hard_total', 0)
        
        easy_rate = profile_data.get('easy_acceptance_rate', 0)
        medium_rate = profile_data.get('medium_acceptance_rate', 0)
        hard_rate = profile_data.get('hard_acceptance_rate', 0)
        
        # Calculate progression metrics
        easy_completion = (easy_solved / easy_total * 100) if easy_total > 0 else 0
        medium_completion = (medium_solved / medium_total * 100) if medium_total > 0 else 0
        hard_completion = (hard_solved / hard_total * 100) if hard_total > 0 else 0
        
        # Determine skill level
        skill_level = "Beginner"
        if easy_solved >= 100 and medium_solved >= 50:
            skill_level = "Intermediate"
        if medium_solved >= 150 and hard_solved >= 25:
            skill_level = "Advanced"
        if hard_solved >= 100 and total_solved >= 500:
            skill_level = "Expert"
        
        # Calculate difficulty ratios
        if total_solved > 0:
            easy_ratio = (easy_solved / total_solved) * 100
            medium_ratio = (medium_solved / total_solved) * 100
            hard_ratio = (hard_solved / total_solved) * 100
        else:
            easy_ratio = medium_ratio = hard_ratio = 0
        
        return {
            "skill_level": skill_level,
            "total_solved": total_solved,
            "difficulty_distribution": {
                "easy": {"solved": easy_solved, "total": easy_total, "ratio": easy_ratio, "completion": easy_completion, "acceptance_rate": easy_rate},
                "medium": {"solved": medium_solved, "total": medium_total, "ratio": medium_ratio, "completion": medium_completion, "acceptance_rate": medium_rate},
                "hard": {"solved": hard_solved, "total": hard_total, "ratio": hard_ratio, "completion": hard_completion, "acceptance_rate": hard_rate}
            },
            "overall_acceptance_rate": profile_data.get('overall_acceptance_rate', 0),
            "strengths": self.analyze_strengths(easy_rate, medium_rate, hard_rate, easy_completion, medium_completion, hard_completion),
            "recommendations": self.get_recommendations(skill_level, easy_solved, medium_solved, hard_solved)
        }
    
    def analyze_strengths(self, easy_rate, medium_rate, hard_rate, easy_comp, medium_comp, hard_comp):
        """Analyze user strengths based on rates and completion"""
        strengths = []
        areas_to_improve = []
        
        if easy_rate > 60:
            strengths.append("Strong Easy problem foundation")
        else:
            areas_to_improve.append("Basic problem-solving skills")
        
        if medium_rate > 40:
            strengths.append("Good Medium problem handling")
        else:
            areas_to_improve.append("Medium difficulty algorithms")
        
        if hard_rate > 20:
            strengths.append("Capable of Hard problems")
        else:
            areas_to_improve.append("Advanced problem-solving")
        
        if easy_comp > 30:
            strengths.append("Good Easy problem coverage")
        
        if medium_comp > 20:
            strengths.append("Solid Medium problem coverage")
        
        if hard_comp > 10:
            strengths.append("Impressive Hard problem coverage")
        
        return {
            "strengths": strengths[:3],
            "areas_to_improve": areas_to_improve[:3]
        }
    
    def get_recommendations(self, skill_level, easy_solved, medium_solved, hard_solved):
        """Get recommendations based on skill level"""
        if skill_level == "Beginner":
            return {
                "focus_areas": [
                    "Master Easy problems fundamentals",
                    "Practice basic data structures (Arrays, Strings)",
                    "Learn time/space complexity basics"
                ],
                "goal": f"Solve {max(0, 100 - easy_solved)} more Easy problems"
            }
        elif skill_level == "Intermediate":
            return {
                "focus_areas": [
                    "Strengthen Medium problem solving",
                    "Learn advanced algorithms (DP, Graphs)",
                    "Start attempting Hard problems"
                ],
                "goal": f"Solve {max(0, 150 - medium_solved)} more Medium problems"
            }
        elif skill_level == "Advanced":
            return {
                "focus_areas": [
                    "Master Hard problems consistently",
                    "Optimize solution efficiency",
                    "Participate in contests regularly"
                ],
                "goal": f"Solve {max(0, 100 - hard_solved)} more Hard problems"
            }
        else:  # Expert
            return {
                "focus_areas": [
                    "Challenge yourself with contest problems",
                    "Mentor others and contribute solutions",
                    "Explore cutting-edge algorithms"
                ],
                "goal": "Maintain high success rates"
            }
    
    async def get_consistency_stats(self, username, heatmap_data):
        """Calculate consistency statistics from heatmap data"""
        if not heatmap_data:
            return None
        
        # Parse submission calendar
        total_days_active = 0
        total_submissions = 0
        current_streak = 0
        max_streak = 0
        
        # Convert timestamps to dates and sort
        submissions_by_date = {}
        
        if isinstance(heatmap_data, dict):
            for timestamp_str, count_str in heatmap_data.items():
                try:
                    timestamp = int(timestamp_str)
                    count = int(count_str)
                    date = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')
                    submissions_by_date[date] = count
                    if count > 0:
                        total_days_active += 1
                        total_submissions += count
                except:
                    continue
        
        # Calculate streaks
        sorted_dates = sorted(submissions_by_date.keys())
        current_streak = 0
        max_streak = 0
        temp_streak = 0
        
        for i, date in enumerate(sorted_dates):
            if submissions_by_date[date] > 0:
                temp_streak += 1
                max_streak = max(max_streak, temp_streak)
                if i == len(sorted_dates) - 1:  # Last date
                    current_streak = temp_streak
            else:
                temp_streak = 0
        
        # Calculate weekly/monthly consistency
        recent_30_days = 0
        recent_7_days = 0
        now = datetime.now()
        
        for date_str, count in submissions_by_date.items():
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d')
                days_ago = (now - date).days
                
                if days_ago <= 7 and count > 0:
                    recent_7_days += 1
                if days_ago <= 30 and count > 0:
                    recent_30_days += 1
            except:
                continue
        
        return {
            "total_days_active": total_days_active,
            "total_submissions": total_submissions,
            "current_streak": current_streak,
            "max_streak": max_streak,
            "recent_activity": {
                "last_7_days": recent_7_days,
                "last_30_days": recent_30_days
            },
            "consistency_score": min(100, (total_days_active / 365) * 100),  # Based on yearly activity
            "avg_submissions_per_active_day": total_submissions / max(1, total_days_active)
        }
    
    async def save_user_data(self, user_data):
        """Save individual user data to JSON file"""
        filename = f"{self.output_dir}/{user_data['leetcode_id']}.json"
        try:
            async with aiofiles.open(filename, 'w') as f:
                await f.write(json.dumps(user_data, indent=2))
            print(f"  💾 Saved data to {filename}")
        except Exception as e:
            print(f"  ❌ Error saving data: {e}")
    
    async def collect_all_data(self):
        """Main function to collect data for all users"""
        users = await self.load_users()
        if not users:
            print("❌ No users found!")
            return
        
        print(f"🚀 Starting data collection for {len(users)} users...")
        
        all_users_data = []
        
        for i, user in enumerate(users, 1):
            print(f"\n📊 Processing user {i}/{len(users)}")
            user_data = await self.collect_user_data(user)
            all_users_data.append(user_data)
            
            # Save individual user data
            await self.save_user_data(user_data)
            
            # Add delay to avoid rate limiting
            await asyncio.sleep(2)
        
        # Save combined data
        combined_filename = f"{self.output_dir}/all_users_data.json"
        try:
            async with aiofiles.open(combined_filename, 'w') as f:
                await f.write(json.dumps(all_users_data, indent=2))
            print(f"\n✅ Saved combined data to {combined_filename}")
        except Exception as e:
            print(f"\n❌ Error saving combined data: {e}")
        
        # Create summary statistics
        await self.create_summary(all_users_data)
        
        print(f"\n🎉 Data collection completed! Check the '{self.output_dir}' folder for results.")
    
    async def create_summary(self, all_users_data):
        """Create summary statistics for the frontend"""
        summary = {
            "total_users": len(all_users_data),
            "successful_collections": len([u for u in all_users_data if "error" not in u]),
            "failed_collections": len([u for u in all_users_data if "error" in u]),
            "skill_level_distribution": {},
            "average_stats": {},
            "top_performers": {},
            "generated_at": datetime.now().isoformat()
        }
        
        # Analyze skill levels
        skill_levels = []
        total_solved_list = []
        
        for user in all_users_data:
            if "error" not in user and user.get("data", {}).get("difficulty_analysis"):
                da = user["data"]["difficulty_analysis"]
                skill_levels.append(da["skill_level"])
                total_solved_list.append(da["total_solved"])
        
        # Skill level distribution
        for level in skill_levels:
            summary["skill_level_distribution"][level] = summary["skill_level_distribution"].get(level, 0) + 1
        
        # Average stats
        if total_solved_list:
            summary["average_stats"] = {
                "avg_total_solved": sum(total_solved_list) / len(total_solved_list),
                "max_total_solved": max(total_solved_list),
                "min_total_solved": min(total_solved_list)
            }
        
        # Top performers
        valid_users = [u for u in all_users_data if "error" not in u and u.get("data", {}).get("difficulty_analysis")]
        
        if valid_users:
            # Top by total solved
            top_by_total = sorted(valid_users, key=lambda x: x["data"]["difficulty_analysis"]["total_solved"], reverse=True)[:5]
            summary["top_performers"]["by_total_solved"] = [
                {
                    "display_name": u["display_name"],
                    "leetcode_id": u["leetcode_id"],
                    "total_solved": u["data"]["difficulty_analysis"]["total_solved"]
                } for u in top_by_total
            ]
        
        # Save summary
        summary_filename = f"{self.output_dir}/summary.json"
        try:
            async with aiofiles.open(summary_filename, 'w') as f:
                await f.write(json.dumps(summary, indent=2))
            print(f"📈 Summary statistics saved to {summary_filename}")
        except Exception as e:
            print(f"❌ Error saving summary: {e}")

async def main():
    """Main function"""
    collector = DataCollector()
    await collector.collect_all_data()

if __name__ == "__main__":
    asyncio.run(main())
