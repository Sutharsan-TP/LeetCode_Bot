"""
Database integration module for Discord bot to connect with lccn_predictor MongoDB
"""
import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient
import os

class LeetCodeAPI:
    """LeetCode API client for fetching user data"""
    
    @staticmethod
    async def fetch_user_profile(username: str) -> Optional[Dict[str, Any]]:
        """Fetch comprehensive user profile from LeetCode"""
        try:
            async with aiohttp.ClientSession() as session:
                # GraphQL query for user profile
                query = """
                query getUserProfile($username: String!) {
                    allQuestionsCount {
                        difficulty
                        count
                    }
                    matchedUser(username: $username) {
                        username
                        profile {
                            realName
                            aboutMe
                            userAvatar
                            location
                            websites
                            skillTags
                            githubUrl
                            twitterUrl
                            linkedinUrl
                        }
                        submitStats: submitStatsGlobal {
                            acSubmissionNum {
                                difficulty
                                count
                                submissions
                            }
                            totalSubmissionNum {
                                difficulty
                                count
                                submissions
                            }
                        }
                        badges {
                            id
                            displayName
                            icon
                            creationDate
                        }
                        upcomingBadges {
                            name
                            icon
                            progress
                        }
                    }
                }
                """
                
                payload = {
                    "query": query,
                    "variables": {"username": username}
                }
                
                async with session.post(
                    "https://leetcode.com/graphql/",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("data", {})
        except Exception as e:
            print(f"Error fetching user profile: {e}")
        return None
    
    @staticmethod
    async def fetch_user_contest_rating(username: str) -> Optional[Dict[str, Any]]:
        """Fetch user contest rating and history"""
        try:
            async with aiohttp.ClientSession() as session:
                query = """
                query getContestRankingData($username: String!) {
                    userContestRanking(username: $username) {
                        attendedContestsCount
                        rating
                        globalRanking
                        totalParticipants
                        topPercentage
                        badge {
                            name
                        }
                    }
                    userContestRankingHistory(username: $username) {
                        attended
                        trendDirection
                        problemsSolved
                        totalProblems
                        finishTimeInSeconds
                        rating
                        ranking
                        contest {
                            title
                            startTime
                        }
                    }
                }
                """
                
                payload = {
                    "query": query,
                    "variables": {"username": username}
                }
                
                async with session.post(
                    "https://leetcode.com/graphql/",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get("data", {})
        except Exception as e:
            print(f"Error fetching contest rating: {e}")
        return None
    
    @staticmethod
    async def fetch_user_submission_calendar(username: str, year: int = None) -> Optional[Dict[str, int]]:
        """Fetch user's submission calendar for heatmap generation"""
        try:
            async with aiohttp.ClientSession() as session:
                # GraphQL query for submission calendar - updated structure
                query = """
                query userSubmissionCalendar($username: String!) {
                    matchedUser(username: $username) {
                        submissionCalendar
                    }
                }
                """
                
                payload = {
                    "query": query,
                    "variables": {"username": username}
                }
                
                async with session.post(
                    "https://leetcode.com/graphql/",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        user_data = data.get("data", {}).get("matchedUser")
                        if user_data and user_data.get("submissionCalendar"):
                            calendar_string = user_data["submissionCalendar"]
                            
                            # Handle if calendar_string is a string (JSON format)
                            if isinstance(calendar_string, str):
                                import json
                                calendar_data = json.loads(calendar_string)
                            else:
                                calendar_data = calendar_string
                            
                            # Convert timestamp keys to date strings and values to integers
                            submission_calendar = {}
                            for timestamp_str, count_str in calendar_data.items():
                                timestamp = int(timestamp_str)
                                date = datetime.fromtimestamp(timestamp)
                                
                                # Filter by year if specified
                                if year is None or date.year == year:
                                    date_str = date.strftime('%Y-%m-%d')
                                    submission_calendar[date_str] = int(count_str)
                            
                            return submission_calendar
        except Exception as e:
            print(f"Error fetching submission calendar: {e}")
        return None

class LeetCodeDatabase:
    """Database handler for LeetCode contest data"""
    
    def __init__(self):
        self.client = None
        self.db = None
        self.connected = False
    
    async def connect(self, connection_string: str = None):
        """Connect to MongoDB database"""
        if not connection_string:
            connection_string = "mongodb://127.0.0.1:27017/"
        
        try:
            self.client = AsyncIOMotorClient(connection_string)
            self.db = self.client.lccn
            # Test connection
            await self.client.admin.command('ping')
            self.connected = True
            print("✅ Connected to LeetCode database")
        except Exception as e:
            print(f"❌ Failed to connect to database: {e}")
            self.connected = False
    
    async def get_latest_contest(self) -> Optional[Dict[str, Any]]:
        """Get the most recent contest"""
        if not self.connected:
            return None
        
        try:
            contest = await self.db.Contest.find_one(
                {"past": True},
                sort=[("startTime", -1)]
            )
            return contest
        except Exception as e:
            print(f"Error fetching latest contest: {e}")
            return None
    
    async def get_next_contest_time(self) -> Optional[datetime]:
        """Calculate next contest time based on weekly schedule (IST)"""
        try:
            import pytz
            IST = pytz.timezone('Asia/Kolkata')
            
            # Get current time in IST
            now_utc = datetime.utcnow().replace(tzinfo=pytz.UTC)
            now_ist = now_utc.astimezone(IST)
            
            # LeetCode contests are typically on Sundays at 10:30 AM UTC (4:00 PM IST)
            days_until_sunday = (6 - now_ist.weekday()) % 7
            if days_until_sunday == 0 and now_ist.hour >= 16:  # 4 PM IST
                days_until_sunday = 7
            
            next_contest_ist = now_ist + timedelta(days=days_until_sunday)
            next_contest_ist = next_contest_ist.replace(hour=16, minute=0, second=0, microsecond=0)  # 4 PM IST
            
            # Convert back to UTC for storage
            return next_contest_ist.astimezone(pytz.UTC).replace(tzinfo=None)
        except Exception as e:
            print(f"Error calculating next contest: {e}")
            return None
    
    async def get_user_contest_record(self, username: str, contest_name: str) -> Optional[Dict[str, Any]]:
        """Get user's record for a specific contest"""
        if not self.connected:
            return None
        
        try:
            # Try archived records first
            record = await self.db.ContestRecordArchive.find_one({
                "username": username,
                "contest_name": contest_name,
                "score": {"$ne": 0}
            })
            
            if not record:
                # Try predicted records
                record = await self.db.ContestRecordPredict.find_one({
                    "username": username,
                    "contest_name": contest_name,
                    "score": {"$ne": 0}
                })
            
            return record
        except Exception as e:
            print(f"Error fetching user contest record: {e}")
            return None
    
    async def get_contest_participants(self, contest_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get participants of a contest"""
        if not self.connected:
            return []
        
        try:
            # Try archived records first
            participants = await self.db.ContestRecordArchive.find({
                "contest_name": contest_name,
                "score": {"$ne": 0}
            }).sort("rank", 1).limit(limit).to_list(None)
            
            if not participants:
                # Try predicted records
                participants = await self.db.ContestRecordPredict.find({
                    "contest_name": contest_name,
                    "score": {"$ne": 0}
                }).sort("rank", 1).limit(limit).to_list(None)
            
            return participants
        except Exception as e:
            print(f"Error fetching contest participants: {e}")
            return []
    
    async def get_user_recent_contests(self, username: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get user's recent contest participations"""
        if not self.connected:
            return []
        
        try:
            # Get from archived records
            recent_contests = await self.db.ContestRecordArchive.find({
                "username": username,
                "score": {"$ne": 0}
            }).sort("finish_time", -1).limit(limit).to_list(None)
            
            return recent_contests
        except Exception as e:
            print(f"Error fetching user recent contests: {e}")
            return []
    
    async def get_contest_by_name(self, contest_name: str) -> Optional[Dict[str, Any]]:
        """Get contest information by name"""
        if not self.connected:
            return None
        
        try:
            contest = await self.db.Contest.find_one({"titleSlug": contest_name})
            return contest
        except Exception as e:
            print(f"Error fetching contest by name: {e}")
            return None
    
    async def get_weekly_summary_data(self, days_back: int = 7) -> Dict[str, Any]:
        """Get data for weekly summary"""
        if not self.connected:
            return {}
        
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_back)
            
            # Get recent contests
            recent_contests = await self.db.Contest.find({
                "startTime": {"$gte": cutoff_date}
            }).sort("startTime", -1).to_list(None)
            
            summary_data = {
                "recent_contests": recent_contests,
                "total_contests": len(recent_contests)
            }
            
            return summary_data
        except Exception as e:
            print(f"Error fetching weekly summary data: {e}")
            return {}
    
    async def get_user_data(self, username: str, data_region: str = "US") -> Optional[Dict[str, Any]]:
        """Get user data from the database"""
        if not self.connected:
            return None
        
        try:
            user = await self.db.User.find_one({
                "username": username,
                "data_region": data_region
            })
            return user
        except Exception as e:
            print(f"Error fetching user data: {e}")
            return None
    
    async def get_user_total_submissions(self, username: str, data_region: str = "US") -> Dict[str, int]:
        """Get user's total submission statistics"""
        if not self.connected:
            return {}
        
        try:
            # Count submissions by user
            pipeline = [
                {
                    "$match": {
                        "username": username,
                        "data_region": data_region
                    }
                },
                {
                    "$group": {
                        "_id": None,
                        "total_submissions": {"$sum": 1},
                        "contests_participated": {"$addToSet": "$contest_name"}
                    }
                }
            ]
            
            result = await self.db.Submission.aggregate(pipeline).to_list(None)
            if result:
                return {
                    "total_submissions": result[0]["total_submissions"],
                    "contests_participated": len(result[0]["contests_participated"])
                }
        except Exception as e:
            print(f"Error fetching user submissions: {e}")
        
        return {"total_submissions": 0, "contests_participated": 0}
    
    async def close(self):
        """Close database connection"""
        if self.client:
            self.client.close()
            self.connected = False
            print("🔌 Database connection closed")

# Global database instance
db = LeetCodeDatabase()
