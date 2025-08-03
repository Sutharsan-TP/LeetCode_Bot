"""
Enhanced Progress Tracking and Analysis System
Provides comprehensive daily/weekly progress tracking, class analysis, and detailed statistics
"""
import json
import sqlite3
from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Tuple
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter
import calendar

@dataclass
class DailyProgress:
    """Daily progress tracking"""
    date: str
    problems_solved: int
    easy_solved: int
    medium_solved: int
    hard_solved: int
    time_spent_minutes: int
    submissions: int
    accepted_submissions: int
    topics_practiced: List[str]
    difficulty_focus: str  # "easy", "medium", "hard", "mixed"
    streaks_active: bool

@dataclass
class WeeklyProgress:
    """Weekly progress aggregation"""
    week_start: str
    week_end: str
    total_problems: int
    easy_count: int
    medium_count: int
    hard_count: int
    daily_average: float
    consistency_score: float  # 0-100 based on how many days were active
    topics_covered: List[str]
    improvement_rate: float  # compared to previous week

@dataclass
class UserSkillProfile:
    """Comprehensive user skill analysis"""
    user_id: str
    username: str
    overall_level: str  # Beginner, Intermediate, Advanced, Expert
    strengths: List[str]  # Topic areas where user excels
    weaknesses: List[str]  # Topic areas needing improvement
    learning_velocity: float  # Problems per week trend
    consistency_rating: float  # How consistent their practice is
    difficulty_preference: str  # Which difficulty they gravitate toward
    recommended_focus: List[str]  # Suggested topics to work on
    estimated_contest_rating: int  # Predicted rating based on solved problems
    skill_progression: Dict[str, float]  # Topic -> skill level (0-100)

@dataclass
class ClassAnalytics:
    """Class-wide analytics and insights"""
    total_students: int
    active_students: int
    average_problems_per_student: float
    top_performers: List[Dict]
    struggling_students: List[Dict]
    class_difficulty_distribution: Dict[str, float]
    popular_topics: List[Tuple[str, int]]
    class_improvement_trend: str  # "improving", "stable", "declining"
    weekly_activity_pattern: Dict[str, float]
    collaboration_opportunities: List[Dict]  # Students who could help each other

class ProgressTracker:
    """Enhanced progress tracking system"""
    
    def __init__(self, db_path: str = "leetcode_progress.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize enhanced database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Daily progress table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                date TEXT NOT NULL,
                problems_solved INTEGER DEFAULT 0,
                easy_solved INTEGER DEFAULT 0,
                medium_solved INTEGER DEFAULT 0,
                hard_solved INTEGER DEFAULT 0,
                time_spent_minutes INTEGER DEFAULT 0,
                submissions INTEGER DEFAULT 0,
                accepted_submissions INTEGER DEFAULT 0,
                topics_practiced TEXT,  -- JSON array
                difficulty_focus TEXT,
                streaks_active BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, date)
            )
        ''')
        
        # Weekly summaries table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weekly_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                week_start TEXT NOT NULL,
                week_end TEXT NOT NULL,
                total_problems INTEGER DEFAULT 0,
                easy_count INTEGER DEFAULT 0,
                medium_count INTEGER DEFAULT 0,
                hard_count INTEGER DEFAULT 0,
                daily_average REAL DEFAULT 0,
                consistency_score REAL DEFAULT 0,
                topics_covered TEXT,  -- JSON array
                improvement_rate REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, week_start)
            )
        ''')
        
        # User skill profiles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS skill_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT UNIQUE NOT NULL,
                username TEXT NOT NULL,
                overall_level TEXT DEFAULT 'Beginner',
                strengths TEXT,  -- JSON array
                weaknesses TEXT,  -- JSON array
                learning_velocity REAL DEFAULT 0,
                consistency_rating REAL DEFAULT 0,
                difficulty_preference TEXT DEFAULT 'easy',
                recommended_focus TEXT,  -- JSON array
                estimated_contest_rating INTEGER DEFAULT 800,
                skill_progression TEXT,  -- JSON object
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Problem solving sessions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS solving_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                problem_id TEXT NOT NULL,
                problem_title TEXT,
                difficulty TEXT,
                topics TEXT,  -- JSON array
                time_spent_seconds INTEGER,
                attempts INTEGER DEFAULT 1,
                solved BOOLEAN DEFAULT FALSE,
                approach_used TEXT,
                notes TEXT,
                session_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def record_daily_activity(self, user_id: str, date_str: str = None, **kwargs):
        """Record or update daily progress"""
        if date_str is None:
            date_str = datetime.now().strftime('%Y-%m-%d')
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Convert topics list to JSON if provided
        topics = kwargs.get('topics_practiced', [])
        if isinstance(topics, list):
            topics_json = json.dumps(topics)
        else:
            topics_json = topics
        
        cursor.execute('''
            INSERT OR REPLACE INTO daily_progress 
            (user_id, date, problems_solved, easy_solved, medium_solved, hard_solved,
             time_spent_minutes, submissions, accepted_submissions, topics_practiced,
             difficulty_focus, streaks_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, date_str,
            kwargs.get('problems_solved', 0),
            kwargs.get('easy_solved', 0),
            kwargs.get('medium_solved', 0),
            kwargs.get('hard_solved', 0),
            kwargs.get('time_spent_minutes', 0),
            kwargs.get('submissions', 0),
            kwargs.get('accepted_submissions', 0),
            topics_json,
            kwargs.get('difficulty_focus', 'mixed'),
            kwargs.get('streaks_active', False)
        ))
        
        conn.commit()
        conn.close()
    
    def get_daily_progress(self, user_id: str, days: int = 30) -> List[DailyProgress]:
        """Get daily progress for user over specified days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        cursor.execute('''
            SELECT date, problems_solved, easy_solved, medium_solved, hard_solved,
                   time_spent_minutes, submissions, accepted_submissions, 
                   topics_practiced, difficulty_focus, streaks_active
            FROM daily_progress 
            WHERE user_id = ? AND date >= ? AND date <= ?
            ORDER BY date DESC
        ''', (user_id, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        results = []
        for row in cursor.fetchall():
            topics = json.loads(row[8]) if row[8] else []
            results.append(DailyProgress(
                date=row[0],
                problems_solved=row[1],
                easy_solved=row[2],
                medium_solved=row[3],
                hard_solved=row[4],
                time_spent_minutes=row[5],
                submissions=row[6],
                accepted_submissions=row[7],
                topics_practiced=topics,
                difficulty_focus=row[9],
                streaks_active=bool(row[10])
            ))
        
        conn.close()
        return results
    
    def calculate_weekly_summary(self, user_id: str, week_start: str = None) -> WeeklyProgress:
        """Calculate and store weekly progress summary"""
        if week_start is None:
            today = datetime.now()
            days_since_monday = today.weekday()
            week_start = (today - timedelta(days=days_since_monday)).strftime('%Y-%m-%d')
        
        week_start_date = datetime.strptime(week_start, '%Y-%m-%d')
        week_end_date = week_start_date + timedelta(days=6)
        week_end = week_end_date.strftime('%Y-%m-%d')
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get daily data for the week
        cursor.execute('''
            SELECT problems_solved, easy_solved, medium_solved, hard_solved, topics_practiced
            FROM daily_progress 
            WHERE user_id = ? AND date >= ? AND date <= ?
        ''', (user_id, week_start, week_end))
        
        daily_data = cursor.fetchall()
        
        # Calculate weekly aggregates
        total_problems = sum(row[0] for row in daily_data)
        easy_count = sum(row[1] for row in daily_data)
        medium_count = sum(row[2] for row in daily_data)
        hard_count = sum(row[3] for row in daily_data)
        
        active_days = len([row for row in daily_data if row[0] > 0])
        daily_average = total_problems / 7 if total_problems > 0 else 0
        consistency_score = (active_days / 7) * 100
        
        # Collect all topics
        all_topics = []
        for row in daily_data:
            if row[4]:
                topics = json.loads(row[4])
                all_topics.extend(topics)
        
        topics_covered = list(set(all_topics))
        
        # Calculate improvement rate (compared to previous week)
        prev_week_start = (week_start_date - timedelta(days=7)).strftime('%Y-%m-%d')
        prev_week_end = (week_start_date - timedelta(days=1)).strftime('%Y-%m-%d')
        
        cursor.execute('''
            SELECT SUM(problems_solved) FROM daily_progress 
            WHERE user_id = ? AND date >= ? AND date <= ?
        ''', (user_id, prev_week_start, prev_week_end))
        
        prev_week_total = cursor.fetchone()[0] or 0
        improvement_rate = ((total_problems - prev_week_total) / max(prev_week_total, 1)) * 100
        
        # Store weekly summary
        cursor.execute('''
            INSERT OR REPLACE INTO weekly_summaries 
            (user_id, week_start, week_end, total_problems, easy_count, medium_count, 
             hard_count, daily_average, consistency_score, topics_covered, improvement_rate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, week_start, week_end, total_problems, easy_count, medium_count,
            hard_count, daily_average, consistency_score, json.dumps(topics_covered),
            improvement_rate
        ))
        
        conn.commit()
        conn.close()
        
        return WeeklyProgress(
            week_start=week_start,
            week_end=week_end,
            total_problems=total_problems,
            easy_count=easy_count,
            medium_count=medium_count,
            hard_count=hard_count,
            daily_average=daily_average,
            consistency_score=consistency_score,
            topics_covered=topics_covered,
            improvement_rate=improvement_rate
        )
    
    def analyze_user_skill_profile(self, user_id: str, username: str) -> UserSkillProfile:
        """Generate comprehensive skill profile for user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get recent activity (last 90 days)
        cursor.execute('''
            SELECT problems_solved, easy_solved, medium_solved, hard_solved, topics_practiced
            FROM daily_progress 
            WHERE user_id = ? AND date >= ?
            ORDER BY date DESC
        ''', (user_id, (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')))
        
        recent_data = cursor.fetchall()
        
        # Calculate totals
        total_problems = sum(row[0] for row in recent_data)
        easy_total = sum(row[1] for row in recent_data)
        medium_total = sum(row[2] for row in recent_data)
        hard_total = sum(row[3] for row in recent_data)
        
        # Determine overall level
        if total_problems >= 500 and hard_total >= 50:
            overall_level = "Expert"
        elif total_problems >= 200 and medium_total >= 50:
            overall_level = "Advanced"
        elif total_problems >= 50 and easy_total >= 30:
            overall_level = "Intermediate"
        else:
            overall_level = "Beginner"
        
        # Analyze topic strengths and weaknesses
        topic_counts = Counter()
        for row in recent_data:
            if row[4]:
                topics = json.loads(row[4])
                topic_counts.update(topics)
        
        most_common_topics = topic_counts.most_common(10)
        strengths = [topic for topic, count in most_common_topics[:3]]
        
        # Calculate learning velocity (problems per week over last 4 weeks)
        cursor.execute('''
            SELECT total_problems FROM weekly_summaries 
            WHERE user_id = ? 
            ORDER BY week_start DESC 
            LIMIT 4
        ''', (user_id,))
        
        recent_weeks = [row[0] for row in cursor.fetchall()]
        learning_velocity = sum(recent_weeks) / len(recent_weeks) if recent_weeks else 0
        
        # Calculate consistency rating
        active_days_last_30 = len([row for row in recent_data[-30:] if row[0] > 0])
        consistency_rating = (active_days_last_30 / 30) * 100
        
        # Determine difficulty preference
        if easy_total > medium_total + hard_total:
            difficulty_preference = "easy"
        elif hard_total > easy_total + medium_total:
            difficulty_preference = "hard"
        else:
            difficulty_preference = "medium"
        
        # Generate recommendations
        recommended_focus = []
        if hard_total < total_problems * 0.1:
            recommended_focus.append("Practice more hard problems")
        if consistency_rating < 50:
            recommended_focus.append("Improve daily consistency")
        if len(strengths) < 3:
            recommended_focus.append("Explore more topic areas")
        
        # Estimate contest rating
        estimated_rating = min(800 + (total_problems * 2) + (hard_total * 10), 3000)
        
        profile = UserSkillProfile(
            user_id=user_id,
            username=username,
            overall_level=overall_level,
            strengths=strengths,
            weaknesses=[],  # Can be calculated based on low performance topics
            learning_velocity=learning_velocity,
            consistency_rating=consistency_rating,
            difficulty_preference=difficulty_preference,
            recommended_focus=recommended_focus,
            estimated_contest_rating=estimated_rating,
            skill_progression={}  # Topic-wise skill levels
        )
        
        # Store profile
        cursor.execute('''
            INSERT OR REPLACE INTO skill_profiles 
            (user_id, username, overall_level, strengths, weaknesses, learning_velocity,
             consistency_rating, difficulty_preference, recommended_focus, 
             estimated_contest_rating, skill_progression)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, username, overall_level, json.dumps(strengths), json.dumps([]),
            learning_velocity, consistency_rating, difficulty_preference,
            json.dumps(recommended_focus), estimated_rating, json.dumps({})
        ))
        
        conn.commit()
        conn.close()
        
        return profile
    
    def get_class_analytics(self, user_ids: List[str]) -> ClassAnalytics:
        """Generate comprehensive class-wide analytics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        total_students = len(user_ids)
        
        # Get recent activity for all users
        user_ids_str = ','.join(['?' for _ in user_ids])
        cursor.execute(f'''
            SELECT user_id, SUM(problems_solved) as total_problems
            FROM daily_progress 
            WHERE user_id IN ({user_ids_str}) AND date >= ?
            GROUP BY user_id
        ''', user_ids + [(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')])
        
        user_totals = dict(cursor.fetchall())
        active_students = len([total for total in user_totals.values() if total > 0])
        average_problems = sum(user_totals.values()) / total_students if total_students > 0 else 0
        
        # Get top performers
        sorted_users = sorted(user_totals.items(), key=lambda x: x[1], reverse=True)
        top_performers = [{"user_id": uid, "problems": total} for uid, total in sorted_users[:5]]
        struggling_students = [{"user_id": uid, "problems": total} for uid, total in sorted_users[-5:] if total < average_problems * 0.5]
        
        # Class difficulty distribution
        cursor.execute(f'''
            SELECT SUM(easy_solved), SUM(medium_solved), SUM(hard_solved)
            FROM daily_progress 
            WHERE user_id IN ({user_ids_str}) AND date >= ?
        ''', user_ids + [(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')])
        
        easy_sum, medium_sum, hard_sum = cursor.fetchone()
        total_class_problems = (easy_sum or 0) + (medium_sum or 0) + (hard_sum or 0)
        
        if total_class_problems > 0:
            class_difficulty_distribution = {
                "easy": (easy_sum or 0) / total_class_problems * 100,
                "medium": (medium_sum or 0) / total_class_problems * 100,
                "hard": (hard_sum or 0) / total_class_problems * 100
            }
        else:
            class_difficulty_distribution = {"easy": 0, "medium": 0, "hard": 0}
        
        conn.close()
        
        return ClassAnalytics(
            total_students=total_students,
            active_students=active_students,
            average_problems_per_student=average_problems,
            top_performers=top_performers,
            struggling_students=struggling_students,
            class_difficulty_distribution=class_difficulty_distribution,
            popular_topics=[],  # Can be calculated from topics_practiced
            class_improvement_trend="stable",  # Can be calculated from weekly trends
            weekly_activity_pattern={},  # Day-wise activity patterns
            collaboration_opportunities=[]  # Students who could help each other
        )

# Global instance
progress_tracker = ProgressTracker()
