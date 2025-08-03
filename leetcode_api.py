"""
LeetCode API integration for fetching user statistics and problem data
"""
import aiohttp
import asyncio
import json
from typing import Dict, Optional, List
from datetime import datetime, timedelta
import time

class LeetCodeAPI:
    """Async LeetCode API client for fetching user data"""
    
    def __init__(self):
        self.graphql_url = "https://leetcode.com/graphql"
        self.rate_limit_delay = 1  # 1 second between requests
        self.last_request_time = 0
    
    async def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    async def _make_graphql_request(self, query: str, variables: dict = None) -> Optional[dict]:
        """Make an async GraphQL request to LeetCode"""
        await self._rate_limit()
        
        payload = {
            'query': query,
            'variables': variables or {}
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.graphql_url,
                    json=payload,
                    headers={
                        'Content-Type': 'application/json',
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    },
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        print(f"❌ GraphQL request failed with status: {response.status}")
                        return None
        except Exception as e:
            print(f"❌ GraphQL request failed: {e}")
            return None
    
    async def get_user_profile(self, username: str) -> Optional[Dict]:
        """Get comprehensive user profile information including all statistics"""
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
                    country
                    company
                    school
                    starRating
                    ranking
                    reputation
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
                languageProblemCount {
                    languageName
                    problemsSolved
                }
            }
        }
        """
        
        variables = {"username": username}
        response = await self._make_graphql_request(query, variables)
        
        if response and 'data' in response and response['data'].get('matchedUser'):
            return response['data']
        return None
    
    async def get_user_stats(self, username: str) -> Optional[Dict]:
        """Get detailed user statistics including easy/medium/hard counts"""
        profile_data = await self.get_user_profile(username)
        if not profile_data or not profile_data.get('matchedUser'):
            return None
        
        user_data = profile_data['matchedUser']
        
        stats = {
            'username': user_data['username'],
            'real_name': user_data['profile'].get('realName', ''),
            'country': user_data['profile'].get('country', ''),
            'company': user_data['profile'].get('company', ''),
            'school': user_data['profile'].get('school', ''),
            'ranking': user_data['profile'].get('ranking', 0),
            'reputation': user_data['profile'].get('reputation', 0),
            'star_rating': user_data['profile'].get('starRating', 0),
            'easy_solved': 0,
            'medium_solved': 0,
            'hard_solved': 0,
            'total_solved': 0,
            'easy_submissions': 0,
            'medium_submissions': 0,
            'hard_submissions': 0,
            'total_submissions': 0
        }
        
        # Parse submission statistics
        if 'submitStats' in user_data and user_data['submitStats']:
            for stat in user_data['submitStats']['acSubmissionNum']:
                difficulty = stat['difficulty']
                count = stat['count']
                submissions = stat['submissions']
                
                if difficulty == 'Easy':
                    stats['easy_solved'] = count
                    stats['easy_submissions'] = submissions
                elif difficulty == 'Medium':
                    stats['medium_solved'] = count
                    stats['medium_submissions'] = submissions
                elif difficulty == 'Hard':
                    stats['hard_solved'] = count
                    stats['hard_submissions'] = submissions
                elif difficulty == 'All':
                    stats['total_solved'] = count
                    stats['total_submissions'] = submissions
        
        return stats
    
    async def get_comprehensive_profile(self, username: str) -> Optional[Dict]:
        """Get comprehensive profile data including all available statistics"""
        profile_data = await self.get_user_profile(username)
        if not profile_data or not profile_data.get('matchedUser'):
            return None
        
        # Extract all questions count for completion percentage
        all_questions = {}
        if 'allQuestionsCount' in profile_data:
            for difficulty_data in profile_data['allQuestionsCount']:
                difficulty = difficulty_data['difficulty']
                count = difficulty_data['count']
                all_questions[difficulty.lower()] = count
        
        user_data = profile_data['matchedUser']
        profile = user_data.get('profile', {})
        
        # Basic profile information
        comprehensive_stats = {
            'username': user_data['username'],
            'real_name': profile.get('realName', ''),
            'about_me': profile.get('aboutMe', ''),
            'avatar_url': profile.get('userAvatar', ''),
            'location': profile.get('location', ''),
            'country': profile.get('country', ''),
            'company': profile.get('company', ''),
            'school': profile.get('school', ''),
            'websites': [],  # Will be populated by separate query if needed
            'github_url': '',  # Will be populated by separate query if needed
            'twitter_url': '',  # Will be populated by separate query if needed
            'linkedin_url': '',  # Will be populated by separate query if needed
            'skill_tags': [],  # Will be populated by separate query if needed
            'star_rating': profile.get('starRating', 0),
            'ranking': profile.get('ranking', 0),
            'reputation': profile.get('reputation', 0),
        }
        
        # Problem solving statistics
        if 'submitStats' in user_data and user_data['submitStats']:
            submit_stats = user_data['submitStats']
            
            # Accepted submissions
            ac_stats = submit_stats.get('acSubmissionNum', [])
            easy_solved = next((item['count'] for item in ac_stats if item['difficulty'] == 'Easy'), 0)
            medium_solved = next((item['count'] for item in ac_stats if item['difficulty'] == 'Medium'), 0)
            hard_solved = next((item['count'] for item in ac_stats if item['difficulty'] == 'Hard'), 0)
            total_solved = easy_solved + medium_solved + hard_solved
            
            # Total submissions
            total_stats = submit_stats.get('totalSubmissionNum', [])
            easy_submissions = next((item['submissions'] for item in total_stats if item['difficulty'] == 'Easy'), 0)
            medium_submissions = next((item['submissions'] for item in total_stats if item['difficulty'] == 'Medium'), 0)
            hard_submissions = next((item['submissions'] for item in total_stats if item['difficulty'] == 'Hard'), 0)
            total_submissions = easy_submissions + medium_submissions + hard_submissions
            
            comprehensive_stats.update({
                'easy_solved': easy_solved,
                'medium_solved': medium_solved,
                'hard_solved': hard_solved,
                'total_solved': total_solved,
                'easy_submissions': easy_submissions,
                'medium_submissions': medium_submissions,
                'hard_submissions': hard_submissions,
                'total_submissions': total_submissions,
                'easy_acceptance_rate': (easy_solved / easy_submissions * 100) if easy_submissions > 0 else 0,
                'medium_acceptance_rate': (medium_solved / medium_submissions * 100) if medium_submissions > 0 else 0,
                'hard_acceptance_rate': (hard_solved / hard_submissions * 100) if hard_submissions > 0 else 0,
                'overall_acceptance_rate': (total_solved / total_submissions * 100) if total_submissions > 0 else 0,
            })
            
            # Completion percentages
            easy_total = all_questions.get('easy', 0)
            medium_total = all_questions.get('medium', 0)
            hard_total = all_questions.get('hard', 0)
            
            if easy_total > 0:
                comprehensive_stats['easy_completion_rate'] = (easy_solved / easy_total * 100)
            if medium_total > 0:
                comprehensive_stats['medium_completion_rate'] = (medium_solved / medium_total * 100)
            if hard_total > 0:
                comprehensive_stats['hard_completion_rate'] = (hard_solved / hard_total * 100)
            
            comprehensive_stats.update({
                'easy_total': easy_total,
                'medium_total': medium_total,
                'hard_total': hard_total,
                'total_available': easy_total + medium_total + hard_total
            })
        
        # Language statistics
        if 'languageProblemCount' in user_data and user_data['languageProblemCount']:
            language_stats = {}
            for lang_data in user_data['languageProblemCount']:
                language_stats[lang_data['languageName']] = lang_data['problemsSolved']
            comprehensive_stats['language_stats'] = language_stats
        
        # Topic/Tag statistics - simplified for now
        comprehensive_stats['tag_stats'] = {
            'advanced': {},
            'intermediate': {},
            'fundamental': {}
        }
        
        # Badges
        if 'badges' in user_data and user_data['badges']:
            comprehensive_stats['badges'] = [
                {
                    'name': badge['displayName'],
                    'icon': badge.get('icon', ''),
                    'creation_date': badge.get('creationDate', '')
                }
                for badge in user_data['badges']
            ]
        
        # Upcoming badges - placeholder for now
        comprehensive_stats['upcoming_badges'] = []
        
        return comprehensive_stats

    async def get_recent_ac_submissions(self, username: str, limit: int = 15) -> Optional[List[Dict]]:
        """Get recent accepted submissions for a user"""
        query = """
        query getRecentAcSubmissions($username: String!, $limit: Int!) {
            recentAcSubmissionList(username: $username, limit: $limit) {
                id
                title
                titleSlug
                timestamp
                statusDisplay
                lang
                url
            }
        }
        """
        
        variables = {
            'username': username,
            'limit': limit
        }
        
        try:
            response = await self._make_graphql_request(query, variables)
            if response and 'data' in response:
                submissions = response['data'].get('recentAcSubmissionList', [])
                if submissions:
                    return submissions
                else:
                    # Empty list could mean privacy settings
                    return None
            return None
        except Exception as e:
            print(f"❌ Error fetching recent submissions for {username}: {e}")
            return None

    async def validate_username(self, username: str) -> bool:
        """Validate if a LeetCode username exists"""
        profile_data = await self.get_user_profile(username)
        return profile_data is not None and profile_data.get('matchedUser') is not None

# Global API instance
leetcode_api = LeetCodeAPI()
