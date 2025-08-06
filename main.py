import discord
from discord.ext import commands, tasks
import time
import os
import aiohttp
import asyncio
from datetime import datetime, timedelta
import pytz
from dotenv import load_dotenv
import json
import calendar
from typing import Dict, List, Optional
from supabase import create_client, Client

from database import db, LeetCodeAPI
from user_manager import user_manager
from leaderboard_manager import leaderboard_manager
from heatmap_generator import heatmap_generator
from enhanced_heatmap_generator import enhanced_heatmap_generator
from enhanced_progress_tracker import progress_tracker
from leetcode_api import leetcode_api

load_dotenv()

# IST timezone
IST = pytz.timezone('Asia/Kolkata')

# Supabase configuration
SUPABASE_URL = "https://xtlxdqvfgzvcrpjrlftz.supabase.co"
SUPABASE_SERVICE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh0bHhkcXZmZ3p2Y3JwanJsZnR6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM5NjUwODcsImV4cCI6MjA2OTU0MTA4N30.y9Vky_p403HZRLA6SmjOJApfH-JEh0qejPVde5MJwmw"

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='.', intents=intents, help_command=None)

SUMMARY_CHANNEL_ID = None
SUMMARY_TIME = "10:00"

async def sync_to_supabase(leetcode_id, display_name, profile_data):
    """Sync user profile data to Supabase database"""
    try:
        if not profile_data:
            return False
            
        # Calculate skill level
        total_solved = profile_data.get('total_solved', 0)
        acceptance_rate = profile_data.get('overall_acceptance_rate', 0)
        
        if total_solved >= 500 and acceptance_rate >= 80:
            skill_level = 'Expert'
        elif total_solved >= 200 and acceptance_rate >= 70:
            skill_level = 'Advanced'
        elif total_solved >= 50 and acceptance_rate >= 60:
            skill_level = 'Intermediate'
        else:
            skill_level = 'Beginner'
        
        # Transform to Supabase format
        supabase_data = {
            'leetcode_id': leetcode_id,
            'display_name': display_name,
            'collected_at': datetime.utcnow().isoformat(),
            'username': profile_data.get('username', leetcode_id),
            'real_name': profile_data.get('real_name'),
            'about_me': profile_data.get('about_me'),
            'avatar_url': profile_data.get('avatar_url'),
            'location': profile_data.get('location'),
            'company': profile_data.get('company'),
            'school': profile_data.get('school'),
            'star_rating': profile_data.get('star_rating'),
            'ranking': profile_data.get('ranking'),
            'reputation': profile_data.get('reputation', 0),
            'easy_solved': profile_data.get('easy_solved', 0),
            'medium_solved': profile_data.get('medium_solved', 0),
            'hard_solved': profile_data.get('hard_solved', 0),
            'total_solved': profile_data.get('total_solved', 0),
            'easy_acceptance_rate': profile_data.get('easy_acceptance_rate', 0),
            'medium_acceptance_rate': profile_data.get('medium_acceptance_rate', 0),
            'hard_acceptance_rate': profile_data.get('hard_acceptance_rate', 0),
            'overall_acceptance_rate': profile_data.get('overall_acceptance_rate', 0),
            'language_stats': profile_data.get('language_stats'),
            'skill_level': skill_level,
            'current_streak': profile_data.get('current_streak', 0),
            'max_streak': profile_data.get('max_streak', 0),
            'total_days_active': profile_data.get('total_days_active', 0),
            'last_7_days_activity': profile_data.get('recent_activity', {}).get('last_7_days', 0),
            'last_30_days_activity': profile_data.get('recent_activity', {}).get('last_30_days', 0),
            'easy_completion': min((profile_data.get('easy_solved', 0) / 800) * 100, 100),
            'medium_completion': min((profile_data.get('medium_solved', 0) / 1700) * 100, 100),
            'hard_completion': min((profile_data.get('hard_solved', 0) / 700) * 100, 100),
            'easy_difficulty_acceptance': profile_data.get('easy_acceptance_rate', 0),
            'medium_difficulty_acceptance': profile_data.get('medium_acceptance_rate', 0),
            'hard_difficulty_acceptance': profile_data.get('hard_acceptance_rate', 0)
        }
        
        # Upsert to Supabase
        result = supabase.table('user_profiles').upsert(
            supabase_data, 
            on_conflict='leetcode_id'
        ).execute()
        
        if result.data:
            print(f"✅ Synced {display_name} to Supabase")
            
            # Record daily progress
            try:
                progress_tracker.record_daily_activity(
                    user_id=leetcode_id,
                    problems_solved=profile_data.get('total_solved', 0),
                    easy_solved=profile_data.get('easy_solved', 0),
                    medium_solved=profile_data.get('medium_solved', 0),
                    hard_solved=profile_data.get('hard_solved', 0),
                    submissions=profile_data.get('total_submissions', 0),
                    accepted_submissions=profile_data.get('accepted_submissions', 0),
                    topics_practiced=profile_data.get('recent_topics', []),
                    difficulty_focus='mixed'
                )
                print(f"✅ Recorded progress for {display_name}")
            except Exception as e:
                print(f"⚠️ Failed to record progress for {display_name}: {e}")
            
            # Trigger hybrid sync to update JSON files
            asyncio.create_task(trigger_hybrid_sync())
            return True
        else:
            print(f"❌ Failed to sync {display_name} to Supabase")
            return False
            
    except Exception as e:
        print(f"❌ Error syncing {display_name} to Supabase: {str(e)}")
        return False

async def trigger_hybrid_sync():
    """Trigger the hybrid sync script to update JSON files from Supabase"""
    try:
        print("🔄 Triggering hybrid sync...")
        import subprocess
        import sys
        
        # Run the hybrid sync script
        result = subprocess.run([
            sys.executable, 'hybrid_sync.py'
        ], capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("✅ Hybrid sync completed successfully")
        else:
            print(f"❌ Hybrid sync failed: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Error triggering hybrid sync: {str(e)}")

@bot.event
async def on_ready():
    print(f'🚀 LeetCode Attendance Tracker logged in as {bot.user.name}!')
    await bot.change_presence(activity=discord.Game(name="Just a detective of sorts 🔍"))
    
    await db.connect()
    
    if not weekly_summary.is_running():
        weekly_summary.start()

@bot.event
async def on_disconnect():
    await db.close()

@bot.command(name='ping')
async def ping(ctx):
    startTime = time.perf_counter()
    message = await ctx.send("Pinging...")
    endTime = time.perf_counter()
    duration = (endTime - startTime) * 1000
    await message.edit(content=f"Pong! \nLatency: {duration:.2f} ms")

@bot.command(name='sync')
async def manual_sync(ctx):
    """Manually trigger hybrid sync from Supabase to JSON"""
    embed = discord.Embed(
        title="🔄 Manual Sync Started",
        description="Syncing data from Supabase to JSON files...",
        color=0x00ffff
    )
    message = await ctx.send(embed=embed)
    
    try:
        await trigger_hybrid_sync()
        
        embed = discord.Embed(
            title="✅ Sync Completed",
            description="Successfully updated JSON files with latest Supabase data",
            color=0x00ff00
        )
        await message.edit(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="❌ Sync Failed",
            description=f"Error during sync: {str(e)}",
            color=0xff0000
        )
        await message.edit(embed=embed)

@bot.command(name='progress')
async def show_progress(ctx, days: int = 30):
    """Show detailed daily progress for a user"""
    discord_id = ctx.author.id
    
    if not user_manager.is_registered(discord_id):
        embed = discord.Embed(
            title="❌ Not Registered",
            description="Please register first using `.register <leetcode_username>`",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    leetcode_username = user_manager.get_leetcode_username(discord_id)
    
    embed = discord.Embed(
        title="📊 Loading Progress Data...",
        description=f"Analyzing {days} days of progress for {leetcode_username}",
        color=0x00ffff
    )
    message = await ctx.send(embed=embed)
    
    try:
        # Get daily progress
        daily_progress = progress_tracker.get_daily_progress(str(discord_id), days)
        
        if not daily_progress:
            embed = discord.Embed(
                title="📊 No Progress Data",
                description="No progress data found. Start solving problems to see your progress!",
                color=0xffa500
            )
            await message.edit(embed=embed)
            return
        
        # Calculate statistics
        total_problems = sum(day.problems_solved for day in daily_progress)
        avg_problems = total_problems / len(daily_progress) if daily_progress else 0
        active_days = len([day for day in daily_progress if day.problems_solved > 0])
        consistency = (active_days / len(daily_progress)) * 100
        
        # Difficulty breakdown
        easy_total = sum(day.easy_solved for day in daily_progress)
        medium_total = sum(day.medium_solved for day in daily_progress)
        hard_total = sum(day.hard_solved for day in daily_progress)
        
        embed = discord.Embed(
            title=f"📊 {leetcode_username}'s Progress ({days} days)",
            color=0x00ff00
        )
        
        embed.add_field(
            name="🔥 Overall Stats",
            value=f"**Total Problems:** {total_problems}\n"
                  f"**Daily Average:** {avg_problems:.1f}\n"
                  f"**Active Days:** {active_days}/{len(daily_progress)}\n"
                  f"**Consistency:** {consistency:.1f}%",
            inline=True
        )
        
        embed.add_field(
            name="🎯 Difficulty Breakdown",
            value=f"🟢 **Easy:** {easy_total}\n"
                  f"🟡 **Medium:** {medium_total}\n"
                  f"🔴 **Hard:** {hard_total}",
            inline=True
        )
        
        # Recent activity
        recent_days = daily_progress[:7]  # Last 7 days
        recent_total = sum(day.problems_solved for day in recent_days)
        
        embed.add_field(
            name="📈 Recent Activity (7 days)",
            value=f"**Problems Solved:** {recent_total}\n"
                  f"**Daily Average:** {recent_total/7:.1f}",
            inline=True
        )
        
        await message.edit(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="❌ Progress Analysis Failed",
            description=f"Error analyzing progress: {str(e)}",
            color=0xff0000
        )
        await message.edit(embed=embed)

@bot.command(name='heatmap2')
async def generate_enhanced_heatmap(ctx, year: int = None):
    """Generate comprehensive heatmap with daily/weekly analysis"""
    discord_id = ctx.author.id
    
    if not user_manager.is_registered(discord_id):
        embed = discord.Embed(
            title="❌ Not Registered",
            description="Please register first using `.register <leetcode_username>`",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    leetcode_username = user_manager.get_leetcode_username(discord_id)
    if year is None:
        year = datetime.now().year
    
    embed = discord.Embed(
        title="🔥 Generating Enhanced Heatmap...",
        description=f"Creating comprehensive analysis for {leetcode_username} ({year})",
        color=0x00ffff
    )
    message = await ctx.send(embed=embed)
    
    try:
        # Get user submission data
        user_data = db.get_user_data(leetcode_username)
        if not user_data:
            embed = discord.Embed(
                title="❌ No Data Found",
                description="No submission data found. Solve some problems first!",
                color=0xff0000
            )
            await message.edit(embed=embed)
            return
        
        # Prepare data for enhanced heatmap
        submission_calendar = user_data.get('submission_calendar', {})
        daily_progress = {}
        
        # Convert daily progress data
        progress_data = progress_tracker.get_daily_progress(str(discord_id), 365)
        for day in progress_data:
            daily_progress[day.date] = {
                'problems_solved': day.problems_solved,
                'easy_solved': day.easy_solved,
                'medium_solved': day.medium_solved,
                'hard_solved': day.hard_solved,
                'topics_practiced': day.topics_practiced
            }
        
        heatmap_data = {
            'username': leetcode_username,
            'submission_calendar': submission_calendar,
            'daily_progress': daily_progress
        }
        
        # Generate enhanced heatmap
        heatmap_buffer = enhanced_heatmap_generator.generate_comprehensive_heatmap(heatmap_data, year)
        
        # Send the heatmap
        file = discord.File(heatmap_buffer, filename=f"{leetcode_username}_enhanced_heatmap_{year}.png")
        
        embed = discord.Embed(
            title=f"🔥 {leetcode_username}'s Enhanced LeetCode Heatmap",
            description=f"Comprehensive analysis for {year}",
            color=0x00ff00
        )
        embed.set_image(url=f"attachment://{leetcode_username}_enhanced_heatmap_{year}.png")
        
        await message.edit(embed=embed, attachments=[file])
        
    except Exception as e:
        embed = discord.Embed(
            title="❌ Heatmap Generation Failed",
            description=f"Error generating heatmap: {str(e)}",
            color=0xff0000
        )
        await message.edit(embed=embed)

@bot.command(name='skillprofile')
async def analyze_skill_profile(ctx, username: str = None):
    """Generate comprehensive skill profile analysis"""
    discord_id = ctx.author.id
    
    if username is None:
        if not user_manager.is_registered(discord_id):
            embed = discord.Embed(
                title="❌ Not Registered",
                description="Please register first using `.register <leetcode_username>`",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
        username = user_manager.get_leetcode_username(discord_id)
    
    embed = discord.Embed(
        title="🧠 Analyzing Skill Profile...",
        description=f"Generating comprehensive analysis for {username}",
        color=0x00ffff
    )
    message = await ctx.send(embed=embed)
    
    try:
        # Generate skill profile
        skill_profile = progress_tracker.analyze_user_skill_profile(str(discord_id), username)
        
        embed = discord.Embed(
            title=f"🧠 {username}'s Skill Profile",
            color=0x9966cc
        )
        
        # Overall level and rating
        embed.add_field(
            name="📈 Overall Assessment",
            value=f"**Skill Level:** {skill_profile.overall_level}\n"
                  f"**Est. Contest Rating:** {skill_profile.estimated_contest_rating}\n"
                  f"**Learning Velocity:** {skill_profile.learning_velocity:.1f} problems/week",
            inline=True
        )
        
        # Consistency and preferences
        embed.add_field(
            name="⚡ Performance Metrics",
            value=f"**Consistency Rating:** {skill_profile.consistency_rating:.1f}%\n"
                  f"**Difficulty Preference:** {skill_profile.difficulty_preference.title()}\n"
                  f"**Problem-Solving Style:** Data-driven",
            inline=True
        )
        
        # Strengths
        if skill_profile.strengths:
            strengths_text = "\n".join([f"• {strength}" for strength in skill_profile.strengths[:5]])
            embed.add_field(
                name="💪 Strengths",
                value=strengths_text,
                inline=False
            )
        
        # Recommendations
        if skill_profile.recommended_focus:
            recommendations_text = "\n".join([f"• {rec}" for rec in skill_profile.recommended_focus[:3]])
            embed.add_field(
                name="🎯 Recommended Focus",
                value=recommendations_text,
                inline=False
            )
        
        # Progress insights
        level_colors = {
            'Beginner': '🟢',
            'Intermediate': '🟡', 
            'Advanced': '🟠',
            'Expert': '🔴'
        }
        
        level_icon = level_colors.get(skill_profile.overall_level, '⚪')
        embed.add_field(
            name="🏆 Current Status",
            value=f"{level_icon} **{skill_profile.overall_level}** Programmer\n"
                  f"📊 Keep up the consistent practice!\n"
                  f"🚀 Focus on {skill_profile.difficulty_preference} problems",
            inline=False
        )
        
        await message.edit(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="❌ Skill Analysis Failed",
            description=f"Error analyzing skill profile: {str(e)}",
            color=0xff0000
        )
        await message.edit(embed=embed)

@bot.command(name='classanalytics')
async def show_class_analytics(ctx):
    """Show comprehensive class-wide analytics"""
    embed = discord.Embed(
        title="📊 Generating Class Analytics...",
        description="Analyzing performance across all registered users",
        color=0x00ffff
    )
    message = await ctx.send(embed=embed)
    
    try:
        # Get all registered users
        all_users = user_manager.get_all_users()
        user_ids = [str(user['discord_id']) for user in all_users]
        
        if not user_ids:
            embed = discord.Embed(
                title="📊 No Data Available",
                description="No registered users found for class analytics",
                color=0xffa500
            )
            await message.edit(embed=embed)
            return
        
        # Generate class analytics
        class_analytics = progress_tracker.get_class_analytics(user_ids)
        
        embed = discord.Embed(
            title="📊 Class Analytics Dashboard",
            description=f"Comprehensive analysis of {class_analytics.total_students} students",
            color=0x9966cc
        )
        
        # Overall stats
        embed.add_field(
            name="👥 Class Overview",
            value=f"**Total Students:** {class_analytics.total_students}\n"
                  f"**Active Students:** {class_analytics.active_students}\n"
                  f"**Activity Rate:** {(class_analytics.active_students/class_analytics.total_students)*100:.1f}%\n"
                  f"**Avg Problems/Student:** {class_analytics.average_problems_per_student:.1f}",
            inline=True
        )
        
        # Difficulty distribution
        difficulty_dist = class_analytics.class_difficulty_distribution
        embed.add_field(
            name="🎯 Class Difficulty Focus",
            value=f"🟢 **Easy:** {difficulty_dist['easy']:.1f}%\n"
                  f"🟡 **Medium:** {difficulty_dist['medium']:.1f}%\n"
                  f"🔴 **Hard:** {difficulty_dist['hard']:.1f}%",
            inline=True
        )
        
        # Top performers
        if class_analytics.top_performers:
            top_performers_text = ""
            for i, performer in enumerate(class_analytics.top_performers[:5], 1):
                user_info = next((u for u in all_users if str(u['discord_id']) == performer['user_id']), None)
                username = user_info['leetcode_username'] if user_info else "Unknown"
                top_performers_text += f"{i}. **{username}**: {performer['problems']} problems\n"
            
            embed.add_field(
                name="🏆 Top Performers (30 days)",
                value=top_performers_text,
                inline=False
            )
        
        # Students needing support
        if class_analytics.struggling_students:
            struggling_text = ""
            for student in class_analytics.struggling_students[:3]:
                user_info = next((u for u in all_users if str(u['discord_id']) == student['user_id']), None)
                username = user_info['leetcode_username'] if user_info else "Unknown"
                struggling_text += f"• **{username}**: {student['problems']} problems\n"
            
            embed.add_field(
                name="💪 Students to Encourage",
                value=struggling_text + "\n*Consider reaching out to provide support!*",
                inline=False
            )
        
        await message.edit(embed=embed)
        
    except Exception as e:
        embed = discord.Embed(
            title="❌ Class Analytics Failed",
            description=f"Error generating class analytics: {str(e)}",
            color=0xff0000
        )
        await message.edit(embed=embed)

@bot.command(name='register')
async def register_user(ctx, leetcode_username: str):
    discord_id = ctx.author.id
    
    if user_manager.is_registered(discord_id):
        current_username = user_manager.get_leetcode_username(discord_id)
        embed = discord.Embed(
            title="⚠️ Already Registered",
            description=f"You are already registered with username **{current_username}**\nUse `.unregister` first if you want to change it.",
            color=0xffaa00
        )
        await ctx.send(embed=embed)
        return
    
    # Register the user
    if user_manager.register_user(discord_id, leetcode_username):
        embed = discord.Embed(
            title="✅ Registration Successful!",
            description=f"Registered **{leetcode_username}** for {ctx.author.mention}",
            color=0x00ff00
        )
        embed.set_footer(text="You can now use attendance tracking commands!")
    else:
        embed = discord.Embed(
            title="❌ Registration Failed",
            description="There was an error registering your username. Please try again.",
            color=0xff0000
        )
    
    await ctx.send(embed=embed)

@bot.command(name='unregister')
async def unregister_user(ctx):
    """Unregister your LeetCode username"""
    discord_id = ctx.author.id
    
    if not user_manager.is_registered(discord_id):
        embed = discord.Embed(
            title="❌ Not Registered",
            description="You are not currently registered. Use `.register <username>` to register.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    current_username = user_manager.get_leetcode_username(discord_id)
    if user_manager.unregister_user(discord_id):
        embed = discord.Embed(
            title="✅ Unregistered Successfully",
            description=f"Removed registration for **{current_username}**",
            color=0x00ff00
        )
    else:
        embed = discord.Embed(
            title="❌ Unregistration Failed",
            description="There was an error removing your registration. Please try again.",
            color=0xff0000
        )
    
    await ctx.send(embed=embed)

@bot.command(name='profile')
async def profile_command(ctx, leetcode_username: str):
    """Get LeetCode profile information for any username (no registration required)"""
    
    # Send initial message
    loading_embed = discord.Embed(
        title="🔍 Fetching Profile...",
        description=f"Getting LeetCode data for **{leetcode_username}**",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Fetch data from LeetCode API
        profile_data = await LeetCodeAPI.fetch_user_profile(leetcode_username)
        contest_data = await LeetCodeAPI.fetch_user_contest_rating(leetcode_username)
        
        # Create comprehensive profile embed
        embed = discord.Embed(
            title=f"👤 LeetCode Profile: {leetcode_username}",
            color=0x5865f2
        )
        
        # Basic info
        embed.add_field(
            name="🔗 Profile Link",
            value=f"[{leetcode_username}](https://leetcode.com/{leetcode_username})",
            inline=False
        )
        
        # Extract user data from the response
        user_data = profile_data.get("matchedUser") if profile_data else None
        
        # Profile details
        if user_data:
            profile = user_data.get("profile", {})
            real_name = profile.get("realName")
            location = profile.get("location")
            avatar_url = profile.get("userAvatar")
            
            profile_info = ""
            if real_name:
                profile_info += f"**Name:** {real_name}\n"
            if location:
                profile_info += f"**Location:** {location}\n"
            
            if profile_info:
                embed.add_field(name="📋 Profile Details", value=profile_info, inline=True)
            
            if avatar_url:
                embed.set_thumbnail(url=avatar_url)
        
        # Problem solving statistics
        if user_data and user_data.get("submitStatsGlobal"):
            submit_stats = user_data["submitStatsGlobal"]
            ac_stats = submit_stats.get("acSubmissionNum", [])
            
            # Parse difficulty stats
            easy_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Easy"), 0)
            medium_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Medium"), 0)
            hard_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Hard"), 0)
            total_solved = easy_solved + medium_solved + hard_solved
            
            problems_text = f"**Total Solved:** {total_solved}\n"
            problems_text += f"🟢 **Easy:** {easy_solved}\n"
            problems_text += f"🟡 **Medium:** {medium_solved}\n" 
            problems_text += f"🔴 **Hard:** {hard_solved}\n"
            
            embed.add_field(name="📊 Problems Solved", value=problems_text, inline=True)
        
        # Contest rating and stats
        contest_info = ""
        if contest_data and contest_data.get("userContestRanking"):
            ranking = contest_data["userContestRanking"]
            rating = ranking.get("rating", 0)
            attended = ranking.get("attendedContestsCount", 0)
            global_rank = ranking.get("globalRanking")
            top_percentage = ranking.get("topPercentage")
            badge = ranking.get("badge", {}).get("name") if ranking.get("badge") else None
            
            contest_info += f"**Rating:** {rating:.0f}\n"
            contest_info += f"**Contests:** {attended}\n"
            if global_rank:
                contest_info += f"**Global Rank:** {global_rank:,}\n"
            if top_percentage:
                contest_info += f"**Top:** {top_percentage:.1f}%\n"
            if badge:
                contest_info += f"**Badge:** {badge}\n"
        
        if contest_info:
            embed.add_field(name="🏆 Contest Stats", value=contest_info, inline=True)
        
        # Badges
        if user_data and user_data.get("badges"):
            badges = user_data["badges"]
            if badges:
                badge_text = ""
                for badge in badges[:5]:  # Show first 5 badges
                    badge_text += f"🏅 {badge['displayName']}\n"
                if len(badges) > 5:
                    badge_text += f"... and {len(badges) - 5} more!"
                
                embed.add_field(name="🏅 Badges", value=badge_text, inline=False)
        
        # Recent contest history
        if contest_data and contest_data.get("userContestRankingHistory"):
            history = contest_data["userContestRankingHistory"][:3]  # Last 3 contests
            if history:
                history_text = ""
                for contest in history:
                    if contest.get("attended"):
                        title = contest.get("contest", {}).get("title", "Unknown Contest")
                        rating = contest.get("rating", 0)
                        rank = contest.get("ranking", 0)
                        solved = contest.get("problemsSolved", 0)
                        total = contest.get("totalProblems", 4)
                        
                        history_text += f"🏆 **{title}**\n"
                        history_text += f"   Rating: {rating:.0f} | Rank: {rank:,} | Solved: {solved}/{total}\n\n"
                
                if history_text:
                    embed.add_field(name="📈 Recent Contests", value=history_text, inline=False)
        
        # Footer with last update
        ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
        embed.set_footer(text=f"Data fetched at {ist_time.strftime('%Y-%m-%d %H:%M')} IST")
        
        await message.edit(embed=embed)
        
    except Exception as e:
        print(f"Error in profile command: {e}")
        error_embed = discord.Embed(
            title="❌ Error Fetching Profile",
            description=f"Could not fetch profile data for **{leetcode_username}**\nPlease check if the username is correct.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

@bot.command(name='stats')
async def stats_command(ctx, leetcode_username: str = None):
    """Get problem-solving statistics (Easy/Medium/Hard counts) for a LeetCode user"""
    
    # If no username provided, try to get it from registered user
    if leetcode_username is None:
        leetcode_username = user_manager.get_leetcode_username(ctx.author.id)
        if not leetcode_username:
            embed = discord.Embed(
                title="❌ Username Required",
                description="Please provide a LeetCode username or register first using `.register <username>`",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
    
    # Send initial loading message
    loading_embed = discord.Embed(
        title="📊 Fetching Statistics...",
        description=f"Getting problem counts for **{leetcode_username}**",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Fetch data from LeetCode API
        profile_data = await LeetCodeAPI.fetch_user_profile(leetcode_username)
        
        if not profile_data or not profile_data.get("matchedUser"):
            error_embed = discord.Embed(
                title="❌ User Not Found",
                description=f"LeetCode user **{leetcode_username}** not found.\nPlease check if the username is correct.",
                color=0xff0000
            )
            await message.edit(embed=error_embed)
            return
        
        user_data = profile_data["matchedUser"]
        
        # Extract problem solving statistics
        if user_data.get("submitStatsGlobal"):
            submit_stats = user_data["submitStatsGlobal"]
            ac_stats = submit_stats.get("acSubmissionNum", [])
            
            # Parse difficulty stats
            easy_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Easy"), 0)
            medium_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Medium"), 0)
            hard_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Hard"), 0)
            total_solved = easy_solved + medium_solved + hard_solved
            
            # Get submission counts for acceptance rate calculation
            total_stats = submit_stats.get("totalSubmissionNum", [])
            easy_submissions = next((item["submissions"] for item in total_stats if item["difficulty"] == "Easy"), 0)
            medium_submissions = next((item["submissions"] for item in total_stats if item["difficulty"] == "Medium"), 0)
            hard_submissions = next((item["submissions"] for item in total_stats if item["difficulty"] == "Hard"), 0)
            
            # Calculate acceptance rates
            easy_rate = (easy_solved / easy_submissions * 100) if easy_submissions > 0 else 0
            medium_rate = (medium_solved / medium_submissions * 100) if medium_submissions > 0 else 0
            hard_rate = (hard_solved / hard_submissions * 100) if hard_submissions > 0 else 0
            total_submissions = easy_submissions + medium_submissions + hard_submissions
            overall_rate = (total_solved / total_submissions * 100) if total_submissions > 0 else 0
            
            # Create embed
            embed = discord.Embed(
                title=f"📊 LeetCode Stats: {leetcode_username}",
                color=0x5865f2
            )
            
            # Main statistics
            stats_text = f"**🎯 Total Solved:** {total_solved}\n"
            stats_text += f"**📈 Acceptance Rate:** {overall_rate:.1f}%\n\n"
            
            stats_text += f"🟢 **Easy:** {easy_solved} ({easy_rate:.1f}%)\n"
            stats_text += f"🟡 **Medium:** {medium_solved} ({medium_rate:.1f}%)\n"
            stats_text += f"🔴 **Hard:** {hard_solved} ({hard_rate:.1f}%)\n"
            
            embed.add_field(name="Problem Statistics", value=stats_text, inline=False)
            
            # Progress bars (visual representation)
            progress_text = f"🟢 {'█' * min(easy_solved // 10, 20)}{'░' * max(0, 20 - easy_solved // 10)} {easy_solved}\n"
            progress_text += f"🟡 {'█' * min(medium_solved // 5, 20)}{'░' * max(0, 20 - medium_solved // 5)} {medium_solved}\n"
            progress_text += f"🔴 {'█' * min(hard_solved // 2, 20)}{'░' * max(0, 20 - hard_solved // 2)} {hard_solved}\n"
            
            embed.add_field(name="Progress Visualization", value=f"```{progress_text}```", inline=False)
            
            # Additional info
            profile = user_data.get("profile", {})
            real_name = profile.get("realName")
            if real_name:
                embed.add_field(name="👤 Name", value=real_name, inline=True)
            
            embed.add_field(name="🔗 Profile", value=f"[View on LeetCode](https://leetcode.com/{leetcode_username})", inline=True)
            
            # Add ranking if available
            total_questions = profile_data.get("allQuestionsCount", [])
            if total_questions:
                easy_total = next((item["count"] for item in total_questions if item["difficulty"] == "Easy"), 0)
                medium_total = next((item["count"] for item in total_questions if item["difficulty"] == "Medium"), 0)
                hard_total = next((item["count"] for item in total_questions if item["difficulty"] == "Hard"), 0)
                
                completion_text = f"Easy: {easy_solved}/{easy_total} ({easy_solved/easy_total*100:.1f}%)\n" if easy_total > 0 else ""
                completion_text += f"Medium: {medium_solved}/{medium_total} ({medium_solved/medium_total*100:.1f}%)\n" if medium_total > 0 else ""
                completion_text += f"Hard: {hard_solved}/{hard_total} ({hard_solved/hard_total*100:.1f}%)" if hard_total > 0 else ""
                
                if completion_text:
                    embed.add_field(name="📈 Completion Rate", value=completion_text, inline=False)
            
            # Set thumbnail if avatar exists
            avatar_url = profile.get("userAvatar")
            if avatar_url:
                embed.set_thumbnail(url=avatar_url)
            
            # Footer with timestamp
            ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
            embed.set_footer(text=f"Last updated: {ist_time.strftime('%Y-%m-%d %H:%M')} IST")
            
        else:
            embed = discord.Embed(
                title="❌ No Statistics Available",
                description=f"No problem-solving statistics found for **{leetcode_username}**",
                color=0xff0000
            )
        
        await message.edit(embed=embed)
        
    except Exception as e:
        print(f"Error in stats command: {e}")
        error_embed = discord.Embed(
            title="❌ Error Fetching Statistics",
            description=f"Could not fetch statistics for **{leetcode_username}**\nPlease try again later or check if the username is correct.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

@bot.command(name='fullprofile', aliases=['fp', 'comprehensive'])
async def comprehensive_profile_command(ctx, leetcode_username: str = None):
    """Get comprehensive LeetCode profile including all statistics, badges, languages, and topics"""
    
    # If no username provided, try to get it from registered user
    if leetcode_username is None:
        leetcode_username = user_manager.get_leetcode_username(ctx.author.id)
        if not leetcode_username:
            embed = discord.Embed(
                title="❌ Username Required",
                description="Please provide a LeetCode username or register first using `.register <username>`",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
    
    # Send initial loading message
    loading_embed = discord.Embed(
        title="🔍 Fetching Comprehensive Profile...",
        description=f"Getting all available data for **{leetcode_username}**\nThis may take a moment...",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Fetch comprehensive data from LeetCode API
        profile_data = await leetcode_api.get_comprehensive_profile(leetcode_username)
        
        if not profile_data:
            error_embed = discord.Embed(
                title="❌ User Not Found",
                description=f"LeetCode user **{leetcode_username}** not found.\nPlease check if the username is correct.",
                color=0xff0000
            )
            await message.edit(embed=error_embed)
            return
        
        # Create main profile embed
        embed = discord.Embed(
            title=f"📋 Comprehensive Profile: {profile_data['username']}",
            color=0x5865f2
        )
        
        # Set avatar if available
        if profile_data.get('avatar_url'):
            embed.set_thumbnail(url=profile_data['avatar_url'])
        
        # Basic Information
        basic_info = ""
        if profile_data.get('real_name'):
            basic_info += f"**👤 Name:** {profile_data['real_name']}\n"
        if profile_data.get('location'):
            basic_info += f"**📍 Location:** {profile_data['location']}\n"
        if profile_data.get('company'):
            basic_info += f"**🏢 Company:** {profile_data['company']}\n"
        if profile_data.get('school'):
            basic_info += f"**🎓 School:** {profile_data['school']}\n"
        if profile_data.get('ranking'):
            basic_info += f"**🏆 Ranking:** {profile_data['ranking']:,}\n"
        
        if basic_info:
            embed.add_field(name="📋 Basic Information", value=basic_info, inline=True)
        
        # Problem Statistics
        stats_text = f"**🎯 Total Solved:** {profile_data.get('total_solved', 0)}\n"
        stats_text += f"**📊 Total Available:** {profile_data.get('total_available', 0)}\n"
        stats_text += f"**📈 Overall Rate:** {profile_data.get('overall_acceptance_rate', 0):.1f}%\n\n"
        
        # Difficulty breakdown
        easy_solved = profile_data.get('easy_solved', 0)
        medium_solved = profile_data.get('medium_solved', 0)
        hard_solved = profile_data.get('hard_solved', 0)
        
        easy_total = profile_data.get('easy_total', 0)
        medium_total = profile_data.get('medium_total', 0)
        hard_total = profile_data.get('hard_total', 0)
        
        stats_text += f"🟢 **Easy:** {easy_solved}/{easy_total} ({profile_data.get('easy_completion_rate', 0):.1f}%)\n"
        stats_text += f"🟡 **Medium:** {medium_solved}/{medium_total} ({profile_data.get('medium_completion_rate', 0):.1f}%)\n"
        stats_text += f"🔴 **Hard:** {hard_solved}/{hard_total} ({profile_data.get('hard_completion_rate', 0):.1f}%)\n"
        
        embed.add_field(name="📊 Problem Statistics", value=stats_text, inline=True)
        
        # Acceptance Rates
        acceptance_text = f"**🎯 Overall:** {profile_data.get('overall_acceptance_rate', 0):.1f}%\n"
        acceptance_text += f"🟢 **Easy:** {profile_data.get('easy_acceptance_rate', 0):.1f}%\n"
        acceptance_text += f"🟡 **Medium:** {profile_data.get('medium_acceptance_rate', 0):.1f}%\n"
        acceptance_text += f"🔴 **Hard:** {profile_data.get('hard_acceptance_rate', 0):.1f}%\n\n"
        
        total_submissions = profile_data.get('total_submissions', 0)
        acceptance_text += f"**📝 Total Submissions:** {total_submissions:,}"
        
        embed.add_field(name="📈 Acceptance Rates", value=acceptance_text, inline=False)
        
        # Language Statistics (top 5)
        if profile_data.get('language_stats'):
            lang_stats = profile_data['language_stats']
            top_languages = sorted(lang_stats.items(), key=lambda x: x[1], reverse=True)[:5]
            
            lang_text = ""
            for lang, count in top_languages:
                lang_text += f"**{lang}:** {count} problems\n"
            
            if lang_text:
                embed.add_field(name="💻 Top Programming Languages", value=lang_text, inline=True)
        
        # Top Topics/Tags
        if profile_data.get('tag_stats'):
            tag_stats = profile_data['tag_stats']
            all_tags = {}
            
            # Combine all tag levels
            for level in ['fundamental', 'intermediate', 'advanced']:
                if level in tag_stats:
                    all_tags.update(tag_stats[level])
            
            if all_tags:
                top_tags = sorted(all_tags.items(), key=lambda x: x[1], reverse=True)[:8]
                tag_text = ""
                for tag, count in top_tags:
                    tag_text += f"**{tag}:** {count}\n"
                
                embed.add_field(name="🏷️ Top Topics", value=tag_text, inline=True)
        
        # Badges (top 5)
        if profile_data.get('badges'):
            badges = profile_data['badges'][:5]
            badge_text = ""
            for badge in badges:
                badge_text += f"🏅 {badge['name']}\n"
            
            if len(profile_data['badges']) > 5:
                badge_text += f"... and {len(profile_data['badges']) - 5} more!"
            
            embed.add_field(name="🏅 Recent Badges", value=badge_text, inline=True)
        
        # Social Links
        social_links = ""
        if profile_data.get('github_url'):
            social_links += f"[GitHub]({profile_data['github_url']}) • "
        if profile_data.get('linkedin_url'):
            social_links += f"[LinkedIn]({profile_data['linkedin_url']}) • "
        if profile_data.get('twitter_url'):
            social_links += f"[Twitter]({profile_data['twitter_url']}) • "
        
        social_links += f"[LeetCode Profile](https://leetcode.com/{profile_data['username']})"
        
        embed.add_field(name="🔗 Links", value=social_links, inline=False)
        
        # About Me
        if profile_data.get('about_me'):
            about_text = profile_data['about_me']
            if len(about_text) > 200:
                about_text = about_text[:200] + "..."
            embed.add_field(name="💭 About", value=about_text, inline=False)
        
        # Footer with timestamp
        ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
        embed.set_footer(text=f"Comprehensive data • Last updated: {ist_time.strftime('%Y-%m-%d %H:%M')} IST")
        
        # Collect all embeds to send together
        embeds_to_send = [embed]
        
        # Add additional embeds for detailed breakdowns if user has significant activity
        if profile_data.get('total_solved', 0) > 50:
            # Create language breakdown embed
            if profile_data.get('language_stats') and len(profile_data['language_stats']) > 5:
                lang_embed = discord.Embed(
                    title=f"💻 Language Breakdown - {profile_data['username']}",
                    color=0x00ff88
                )
                
                lang_stats = profile_data['language_stats']
                sorted_langs = sorted(lang_stats.items(), key=lambda x: x[1], reverse=True)
                
                lang_text = ""
                for i, (lang, count) in enumerate(sorted_langs[:15]):
                    lang_text += f"**{i+1}.** {lang}: {count} problems\n"
                
                lang_embed.description = lang_text
                embeds_to_send.append(lang_embed)
            
            # Create topic breakdown embed
            if profile_data.get('tag_stats'):
                topic_embed = discord.Embed(
                    title=f"🏷️ Topic Mastery - {profile_data['username']}",
                    color=0xff6b35
                )
                
                tag_stats = profile_data['tag_stats']
                
                # Fundamental topics
                if tag_stats.get('fundamental'):
                    fund_topics = sorted(tag_stats['fundamental'].items(), key=lambda x: x[1], reverse=True)[:5]
                    fund_text = "\n".join([f"• {topic}: {count}" for topic, count in fund_topics])
                    if fund_text:
                        topic_embed.add_field(name="🟢 Fundamental", value=fund_text, inline=True)
                
                # Intermediate topics
                if tag_stats.get('intermediate'):
                    inter_topics = sorted(tag_stats['intermediate'].items(), key=lambda x: x[1], reverse=True)[:5]
                    inter_text = "\n".join([f"• {topic}: {count}" for topic, count in inter_topics])
                    if inter_text:
                        topic_embed.add_field(name="🟡 Intermediate", value=inter_text, inline=True)
                
                # Advanced topics
                if tag_stats.get('advanced'):
                    adv_topics = sorted(tag_stats['advanced'].items(), key=lambda x: x[1], reverse=True)[:5]
                    adv_text = "\n".join([f"• {topic}: {count}" for topic, count in adv_topics])
                    if adv_text:
                        topic_embed.add_field(name="🔴 Advanced", value=adv_text, inline=True)
                
                embeds_to_send.append(topic_embed)
        
        # Send all embeds together in a single message
        await message.edit(embeds=embeds_to_send)
        
    except Exception as e:
        print(f"Error in comprehensive profile command: {e}")
        error_embed = discord.Embed(
            title="❌ Error Fetching Profile",
            description=f"Could not fetch comprehensive profile for **{leetcode_username}**\nPlease try again later or check if the username is correct.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

@bot.command(name='testapi')
async def test_api_command(ctx, username: str = "lee215"):
    """Test the LeetCode API with a known username"""
    await ctx.send(f"🔍 Testing API with username: {username}")
    
    try:
        # Test with a simple query first
        await ctx.send("📡 Testing basic connection...")
        
        # Test basic validation
        is_valid = await leetcode_api.validate_username(username)
        await ctx.send(f"✅ Username validation: {is_valid}")
        
        if not is_valid:
            await ctx.send("❌ Username validation failed, stopping test.")
            return
        
        # Test profile fetch
        await ctx.send("📊 Testing profile fetch...")
        profile_data = await leetcode_api.get_user_profile(username)
        if profile_data and profile_data.get('matchedUser'):
            user_data = profile_data['matchedUser']
            await ctx.send(f"✅ Profile fetch successful for: {user_data['username']}")
            
            # Test stats parsing
            if user_data.get('submitStats'):
                stats = user_data['submitStats']['acSubmissionNum']
                easy = next((s['count'] for s in stats if s['difficulty'] == 'Easy'), 0)
                medium = next((s['count'] for s in stats if s['difficulty'] == 'Medium'), 0)
                hard = next((s['count'] for s in stats if s['difficulty'] == 'Hard'), 0)
                await ctx.send(f"✅ Stats: Easy={easy}, Medium={medium}, Hard={hard}")
                
                # Test language stats
                if user_data.get('languageProblemCount'):
                    lang_count = len(user_data['languageProblemCount'])
                    await ctx.send(f"✅ Languages: Found {lang_count} programming languages")
                else:
                    await ctx.send("⚠️ No language stats found")
                    
            else:
                await ctx.send("❌ No submit stats found")
                
            # Test comprehensive profile
            await ctx.send("🔍 Testing comprehensive profile...")
            comp_profile = await leetcode_api.get_comprehensive_profile(username)
            if comp_profile:
                await ctx.send(f"✅ Comprehensive profile: {len(comp_profile)} fields")
            else:
                await ctx.send("❌ Comprehensive profile failed")
                
        else:
            await ctx.send("❌ Profile fetch failed")
            
    except Exception as e:
        await ctx.send(f"❌ Error: {type(e).__name__}: {str(e)}")
        print(f"Full error: {e}")
        import traceback
        traceback.print_exc()

@bot.command(name='difficulty_analysis', aliases=['da', 'progression'])
async def difficulty_analysis_command(ctx, leetcode_username: str = None):
    """Analyze user's problem-solving progression across difficulty levels with detailed insights"""
    
    # If no username provided, try to get it from registered user
    if leetcode_username is None:
        leetcode_username = user_manager.get_leetcode_username(ctx.author.id)
        if not leetcode_username:
            embed = discord.Embed(
                title="❌ Username Required",
                description="Please provide a LeetCode username or register first using `.register <username>`",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
    
    # Send initial loading message
    loading_embed = discord.Embed(
        title="📊 Analyzing Difficulty Progression...",
        description=f"Getting detailed analysis for **{leetcode_username}**\nThis may take a moment...",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Fetch comprehensive data from LeetCode API
        profile_data = await leetcode_api.get_comprehensive_profile(leetcode_username)
        
        if not profile_data:
            error_embed = discord.Embed(
                title="❌ User Not Found",
                description=f"LeetCode user **{leetcode_username}** not found.\nPlease check if the username is correct.",
                color=0xff0000
            )
            await message.edit(embed=error_embed)
            return
        
        # Extract data for analysis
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
        
        # Analyze skill level progression
        skill_level = "Beginner"
        if easy_solved >= 100 and medium_solved >= 50:
            skill_level = "Intermediate"
        if medium_solved >= 150 and hard_solved >= 25:
            skill_level = "Advanced"
        if hard_solved >= 100 and total_solved >= 500:
            skill_level = "Expert"
        
        # Calculate difficulty ratio for analysis
        if total_solved > 0:
            easy_ratio = (easy_solved / total_solved) * 100
            medium_ratio = (medium_solved / total_solved) * 100
            hard_ratio = (hard_solved / total_solved) * 100
        else:
            easy_ratio = medium_ratio = hard_ratio = 0
        
        # Create main analysis embed
        embed = discord.Embed(
            title=f"📊 Difficulty Analysis: {profile_data['username']}",
            color=0x5865f2
        )
        
        # Set avatar if available
        if profile_data.get('avatar_url'):
            embed.set_thumbnail(url=profile_data['avatar_url'])
        
        # Overall Statistics
        overall_stats = f"**🎯 Total Problems:** {total_solved}\n"
        overall_stats += f"**📈 Skill Level:** {skill_level}\n"
        overall_stats += f"**⭐ Overall Rate:** {profile_data.get('overall_acceptance_rate', 0):.1f}%\n\n"
        
        # Difficulty Distribution
        overall_stats += f"**📊 Problem Distribution:**\n"
        overall_stats += f"🟢 Easy: {easy_ratio:.1f}% ({easy_solved})\n"
        overall_stats += f"🟡 Medium: {medium_ratio:.1f}% ({medium_solved})\n"
        overall_stats += f"🔴 Hard: {hard_ratio:.1f}% ({hard_solved})"
        
        embed.add_field(name="📋 Overview", value=overall_stats, inline=True)
        
        # Completion Analysis
        completion_analysis = f"**🎯 Completion Rates:**\n"
        completion_analysis += f"🟢 Easy: {easy_completion:.1f}% ({easy_solved}/{easy_total})\n"
        completion_analysis += f"🟡 Medium: {medium_completion:.1f}% ({medium_solved}/{medium_total})\n"
        completion_analysis += f"🔴 Hard: {hard_completion:.1f}% ({hard_solved}/{hard_total})\n\n"
        
        # Visual progress bars
        easy_bar = "█" * min(int(easy_completion // 5), 20)
        medium_bar = "█" * min(int(medium_completion // 5), 20)
        hard_bar = "█" * min(int(hard_completion // 5), 20)
        
        completion_analysis += f"**📊 Progress Bars:**\n"
        completion_analysis += f"🟢 {easy_bar}{'░' * (20 - len(easy_bar))} {easy_completion:.1f}%\n"
        completion_analysis += f"🟡 {medium_bar}{'░' * (20 - len(medium_bar))} {medium_completion:.1f}%\n"
        completion_analysis += f"🔴 {hard_bar}{'░' * (20 - len(hard_bar))} {hard_completion:.1f}%"
        
        embed.add_field(name="📈 Completion Analysis", value=completion_analysis, inline=True)
        
        # Acceptance Rate Analysis
        acceptance_analysis = f"**🎯 Acceptance Rates:**\n"
        acceptance_analysis += f"🟢 Easy: {easy_rate:.1f}%\n"
        acceptance_analysis += f"🟡 Medium: {medium_rate:.1f}%\n"
        acceptance_analysis += f"🔴 Hard: {hard_rate:.1f}%\n\n"
        
        # Rate comparison analysis
        if easy_rate > 70:
            easy_feedback = "Excellent"
        elif easy_rate > 50:
            easy_feedback = "Good"
        else:
            easy_feedback = "Needs Improvement"
        
        if medium_rate > 50:
            medium_feedback = "Excellent"
        elif medium_rate > 30:
            medium_feedback = "Good"
        else:
            medium_feedback = "Needs Improvement"
        
        if hard_rate > 30:
            hard_feedback = "Excellent"
        elif hard_rate > 15:
            hard_feedback = "Good"
        else:
            hard_feedback = "Needs Improvement"
        
        acceptance_analysis += f"**📊 Performance:**\n"
        acceptance_analysis += f"🟢 Easy: {easy_feedback}\n"
        acceptance_analysis += f"🟡 Medium: {medium_feedback}\n"
        acceptance_analysis += f"🔴 Hard: {hard_feedback}"
        
        embed.add_field(name="🎯 Success Rate Analysis", value=acceptance_analysis, inline=False)
        
        # Skill Assessment and Recommendations
        recommendations = ""
        if skill_level == "Beginner":
            recommendations = "**🎯 Focus Areas:**\n"
            recommendations += "• Master Easy problems fundamentals\n"
            recommendations += "• Practice basic data structures (Arrays, Strings)\n"
            recommendations += "• Learn time/space complexity basics\n"
            recommendations += f"**📚 Goal:** Solve {max(0, 100 - easy_solved)} more Easy problems"
        
        elif skill_level == "Intermediate":
            recommendations = "**🎯 Focus Areas:**\n"
            recommendations += "• Strengthen Medium problem solving\n"
            recommendations += "• Learn advanced algorithms (DP, Graphs)\n"
            recommendations += "• Start attempting Hard problems\n"
            recommendations += f"**📚 Goal:** Solve {max(0, 150 - medium_solved)} more Medium problems"
        
        elif skill_level == "Advanced":
            recommendations = "**🎯 Focus Areas:**\n"
            recommendations += "• Master Hard problems consistently\n"
            recommendations += "• Optimize solution efficiency\n"
            recommendations += "• Participate in contests regularly\n"
            recommendations += f"**📚 Goal:** Solve {max(0, 100 - hard_solved)} more Hard problems"
        
        else:  # Expert
            recommendations = "**🎯 Maintain Excellence:**\n"
            recommendations += "• Challenge yourself with contest problems\n"
            recommendations += "• Mentor others and contribute solutions\n"
            recommendations += "• Explore cutting-edge algorithms\n"
            recommendations += "**📚 Goal:** Maintain high success rates"
        
        embed.add_field(name="🚀 Skill Development", value=recommendations, inline=False)
        
        # Strength Analysis
        strength_analysis = ""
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
        
        if easy_completion > 30:
            strengths.append("Good Easy problem coverage")
        
        if medium_completion > 20:
            strengths.append("Solid Medium problem coverage")
        
        if hard_completion > 10:
            strengths.append("Impressive Hard problem coverage")
        
        if strengths:
            strength_analysis += f"**💪 Strengths:**\n"
            for strength in strengths[:3]:  # Top 3 strengths
                strength_analysis += f"• {strength}\n"
        
        if areas_to_improve:
            strength_analysis += f"\n**📚 Areas to Improve:**\n"
            for area in areas_to_improve[:3]:  # Top 3 areas
                strength_analysis += f"• {area}\n"
        
        if strength_analysis:
            embed.add_field(name="💡 Insights", value=strength_analysis, inline=False)
        
        # Footer with timestamp
        ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
        embed.set_footer(text=f"Difficulty analysis • Last updated: {ist_time.strftime('%Y-%m-%d %H:%M')} IST")
        
        await message.edit(embed=embed)
        
    except Exception as e:
        print(f"Error in difficulty analysis command: {e}")
        error_embed = discord.Embed(
            title="❌ Error Generating Analysis",
            description=f"Could not generate difficulty analysis for **{leetcode_username}**\nPlease try again later or check if the username is correct.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

@bot.command(name='recent_ac', aliases=['recent', 'last_solved'])
async def recent_ac_command(ctx, username: str = None, limit: int = 10):
    """Get recent accepted submissions (if privacy allows)"""
    
    # If no username provided, try to get it from registered user
    if username is None:
        username = user_manager.get_leetcode_username(ctx.author.id)
        if not username:
            embed = discord.Embed(
                title="❌ Username Required",
                description="Please provide a LeetCode username or register first using `.register <username>`",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
    
    if limit > 20:
        limit = 20  # Cap at 20
    elif limit < 1:
        limit = 10
    
    # Send initial loading message
    loading_embed = discord.Embed(
        title="🔍 Fetching Recent Submissions...",
        description=f"Getting last {limit} AC submissions for **{username}**",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Multiple approaches to get recent submissions (privacy bypass attempts)
        recent_submissions = None
        
        # Method 1: Try the standard API first
        recent_submissions = await leetcode_api.get_recent_ac_submissions(username, limit)
        
        # Method 2: If standard fails, try alternative GraphQL query structures
        if not recent_submissions:
            print(f"🔄 Trying alternative methods for {username}...")
            
            # Try submission calendar approach to get recent activity dates
            try:
                query_calendar = """
                query userSubmissionCalendar($username: String!) {
                    matchedUser(username: $username) {
                        submissionCalendar
                        submitStats {
                            acSubmissionNum {
                                difficulty
                                count
                            }
                        }
                    }
                }
                """
                
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        "https://leetcode.com/graphql",
                        json={"query": query_calendar, "variables": {"username": username}},
                        headers={
                            "Content-Type": "application/json",
                            "Referer": "https://leetcode.com",
                            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                        }
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            user_data = data.get('data', {}).get('matchedUser')
                            
                            if user_data and user_data.get('submissionCalendar'):
                                # Parse submission calendar to find recent activity
                                import json
                                calendar_data = user_data['submissionCalendar']
                                if isinstance(calendar_data, str):
                                    calendar_data = json.loads(calendar_data)
                                
                                # Get recent dates with submissions
                                recent_dates = []
                                current_time = datetime.now().timestamp()
                                
                                for timestamp_str, count_str in calendar_data.items():
                                    timestamp = int(timestamp_str)
                                    count = int(count_str)
                                    
                                    # Only consider submissions from last 30 days
                                    if count > 0 and (current_time - timestamp) < (30 * 24 * 3600):
                                        date = datetime.fromtimestamp(timestamp)
                                        recent_dates.append((date.strftime('%Y-%m-%d'), count))
                                
                                # Sort by date descending
                                recent_dates.sort(key=lambda x: x[0], reverse=True)
                                
                                if recent_dates:
                                    print(f"✅ Found recent activity via calendar: {len(recent_dates)} days")
                                    
                                    # Create mock submission data from calendar
                                    mock_submissions = []
                                    for i, (date, count) in enumerate(recent_dates[:limit]):
                                        for j in range(min(count, 3)):  # Max 3 per day to avoid spam
                                            mock_submissions.append({
                                                'title': f'Problem solved on {date}',
                                                'titleSlug': '',
                                                'timestamp': str(int(datetime.strptime(date, '%Y-%m-%d').timestamp())),
                                                'lang': 'Unknown',
                                                'statusDisplay': 'Accepted'
                                            })
                                    
                                    recent_submissions = mock_submissions[:limit] if mock_submissions else None
            except Exception as e:
                print(f"Calendar method failed: {e}")
        
        # Method 3: Try profile-based approach to get problem stats
        if not recent_submissions:
            try:
                profile_data = await leetcode_api.get_user_profile(username)
                if profile_data and profile_data.get('matchedUser'):
                    user_data = profile_data['matchedUser']
                    
                    # Try to get solved problems count and estimate recent activity
                    if user_data.get('submitStats'):
                        stats = user_data['submitStats']['acSubmissionNum']
                        total_solved = sum(s['count'] for s in stats)
                        
                        if total_solved > 0:
                            print(f"📊 User has {total_solved} total solutions, creating activity estimate...")
                            
                            # Create estimated recent activity
                            mock_submissions = []
                            for i in range(min(limit, 5)):  # Conservative estimate
                                mock_submissions.append({
                                    'title': f'Recent Problem #{i+1}',
                                    'titleSlug': '',
                                    'timestamp': str(int((datetime.now() - timedelta(days=i)).timestamp())),
                                    'lang': 'Unknown',
                                    'statusDisplay': 'Accepted (Estimated)'
                                })
                            
                            recent_submissions = mock_submissions
            except Exception as e:
                print(f"Profile estimation method failed: {e}")
        
        # Method 4: Try different endpoint variations
        if not recent_submissions:
            alternative_queries = [
                # Try without limit
                """
                query($username: String!) {
                    recentAcSubmissionList(username: $username) {
                        id
                        title
                        titleSlug
                        timestamp
                        lang
                    }
                }
                """,
                # Try different query name
                """
                query getSubmissions($username: String!) {
                    matchedUser(username: $username) {
                        recentSubmissionList(last: 10) {
                            title
                            titleSlug
                            timestamp
                            lang
                        }
                    }
                }
                """,
            ]
            
            for i, query in enumerate(alternative_queries):
                try:
                    print(f"🔄 Trying alternative query {i+1}...")
                    async with aiohttp.ClientSession() as session:
                        async with session.post(
                            "https://leetcode.com/graphql",
                            json={"query": query, "variables": {"username": username}},
                            headers={
                                "Content-Type": "application/json",
                                "Referer": "https://leetcode.com",
                                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                                "X-Requested-With": "XMLHttpRequest"
                            }
                        ) as response:
                            if response.status == 200:
                                data = await response.json()
                                
                                # Try different response structures
                                submissions = None
                                if 'data' in data:
                                    submissions = data['data'].get('recentAcSubmissionList')
                                    if not submissions and 'matchedUser' in data['data']:
                                        submissions = data['data']['matchedUser'].get('recentSubmissionList')
                                
                                if submissions:
                                    print(f"✅ Alternative query {i+1} succeeded!")
                                    recent_submissions = submissions[:limit]
                                    break
                except Exception as e:
                    print(f"Alternative query {i+1} failed: {e}")
                    continue
        
        if not recent_submissions:
            # Check if user exists by trying to get basic profile
            try:
                profile_check = await leetcode_api.get_user_profile(username)
                if not profile_check or not profile_check.get("matchedUser"):
                    error_embed = discord.Embed(
                        title="❌ User Not Found",
                        description=f"LeetCode user **{username}** not found.\nPlease check if the username is correct.",
                        color=0xff0000
                    )
                else:
                    error_embed = discord.Embed(
                        title="🔒 Submissions Not Available",
                        description=f"Recent submissions for **{username}** are not publicly available.\n\n**Possible reasons:**\n• User has enabled privacy settings\n• User has no recent submissions\n• User hasn't solved problems recently",
                        color=0xff6600
                    )
                    error_embed.add_field(
                        name="💡 What you can see instead",
                        value="• Use `.stats` for problem counts\n• Use `.profile` for basic profile info\n• Use `.fullprofile` for comprehensive data",
                        inline=False
                    )
            except:
                error_embed = discord.Embed(
                    title="❌ User Not Found",
                    description=f"LeetCode user **{username}** not found.\nPlease check if the username is correct.",
                    color=0xff0000
                )
            
            await message.edit(embed=error_embed)
            return
        
        # Create embed with recent submissions
        embed = discord.Embed(
            title=f"🎯 Recent AC Submissions: {username}",
            description=f"Last {len(recent_submissions)} accepted solutions",
            color=0x00ff88
        )
        
        # Determine data source and add appropriate note
        data_source = "🔓 Public Submissions"
        if any('Estimated' in str(sub.get('statusDisplay', '')) for sub in recent_submissions):
            data_source = "📊 Estimated Activity"
        elif any('Problem solved on' in str(sub.get('title', '')) for sub in recent_submissions):
            data_source = "📅 Calendar-based Activity"
        
        embed.add_field(name="📡 Data Source", value=data_source, inline=True)
        
        # Try to get avatar from profile
        try:
            profile_data = await LeetCodeAPI.fetch_user_profile(username)
            if profile_data and profile_data.get('matchedUser', {}).get('profile', {}).get('userAvatar'):
                embed.set_thumbnail(url=profile_data['matchedUser']['profile']['userAvatar'])
        except:
            pass  # Continue without avatar if fails
        
        submissions_text = ""
        max_entries = min(len(recent_submissions), 8)  # Limit to 8 entries max
        
        for i, submission in enumerate(recent_submissions[:max_entries], 1):
            title = submission.get('title', 'Unknown Problem')
            title_slug = submission.get('titleSlug', '')
            timestamp = submission.get('timestamp', '')
            lang = submission.get('lang', 'Unknown')
            status = submission.get('statusDisplay', 'Accepted')
            
            # Truncate very long titles
            if len(title) > 40:
                title = title[:37] + "..."
            
            # Convert timestamp to readable format
            if timestamp:
                try:
                    from datetime import datetime
                    dt = datetime.fromtimestamp(int(timestamp))
                    time_str = dt.strftime('%m/%d %H:%M')
                except:
                    time_str = "Unknown time"
            else:
                time_str = "Unknown time"
            
            # Create problem URL (only if we have a valid slug)
            if title_slug and not title.startswith('Problem solved on') and not title.startswith('Recent Problem'):
                problem_url = f"https://leetcode.com/problems/{title_slug}/"
                title_display = f"[{title}]({problem_url})"
            else:
                title_display = title
            
            # Build compact submission line with status info
            submission_line = f"**{i}.** {title_display}\n"
            submission_line += f"    💻 {lang} • ⏰ {time_str}"
            
            # Add status if it's not standard "Accepted"
            if status != "Accepted":
                submission_line += f" • 📋 {status}"
            
            submission_line += "\n\n"
            
            # Check if adding this submission would exceed the limit
            if len(submissions_text + submission_line) > 850:  # Conservative limit
                submissions_text += f"*...and {len(recent_submissions) - i + 1} more*"
                break
            
            submissions_text += submission_line
        
        # Add info about truncation if we hit the limit
        if len(recent_submissions) > max_entries:
            submissions_text += f"*...and {len(recent_submissions) - max_entries} more (use smaller limit)*"
        
        # Final safety check
        if len(submissions_text) > 1000:
            submissions_text = submissions_text[:950] + "...\n\n*List truncated*"
        
        embed.add_field(name="Recent Solutions", value=submissions_text or "No submissions found", inline=False)
        
        # Add summary stats if we have data
        if recent_submissions:
            languages = {}
            for sub in recent_submissions:
                lang = sub.get('lang', 'Unknown')
                languages[lang] = languages.get(lang, 0) + 1
            
            # Show top languages used
            top_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)[:3]
            lang_text = " • ".join([f"{lang}: {count}" for lang, count in top_langs])
            
            embed.add_field(name="📊 Languages Used", value=lang_text, inline=True)
            embed.add_field(name="📈 Timeframe", value=f"Last {len(recent_submissions)} submissions", inline=True)
        
        # Add privacy bypass information
        bypass_info = ""
        if data_source == "📅 Calendar-based Activity":
            bypass_info = "🔓 **Privacy Bypass:** Using submission calendar data"
        elif data_source == "📊 Estimated Activity":
            bypass_info = "🔍 **Smart Estimation:** Based on profile statistics"
        elif data_source == "🔓 Public Submissions":
            bypass_info = "✅ **Direct Access:** Full submission data available"
        
        if bypass_info:
            embed.add_field(name="🛡️ Method", value=bypass_info, inline=False)
        
        # Add profile link
        embed.add_field(
            name="🔗 Profile",
            value=f"[View Full Profile](https://leetcode.com/{username})",
            inline=True
        )
        
        # Footer with timestamp
        ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
        embed.set_footer(text=f"Recent submissions • Last updated: {ist_time.strftime('%Y-%m-%d %H:%M')} IST")
        
        await message.edit(embed=embed)
        
    except Exception as e:
        print(f"Error fetching recent submissions: {e}")
        
        # Try to determine if it's a privacy issue or other error
        try:
            # Check if user exists
            profile_check = await LeetCodeAPI.fetch_user_profile(username)
            if profile_check and profile_check.get("matchedUser"):
                # User exists but submissions not available
                error_embed = discord.Embed(
                    title="🔒 Submissions Private",
                    description=f"Recent submissions for **{username}** are not publicly available.\n\n**This usually means:**\n• User has enabled privacy settings for submissions\n• LeetCode API restrictions",
                    color=0xff6600
                )
                error_embed.add_field(
                    name="💡 Alternative Commands",
                    value="• `.stats {username}` - View problem statistics\n• `.profile {username}` - View public profile\n• `.fullprofile {username}` - Comprehensive profile",
                    inline=False
                )
            else:
                # User doesn't exist
                error_embed = discord.Embed(
                    title="❌ User Not Found",
                    description=f"LeetCode user **{username}** not found.\nPlease check if the username is correct.",
                    color=0xff0000
                )
        except:
            # General error
            error_embed = discord.Embed(
                title="❌ Error Fetching Submissions",
                description=f"Could not fetch recent submissions for **{username}**\n\nThis could be due to:\n• Privacy settings\n• API limitations\n• Network issues",
                color=0xff0000
            )
        
        await message.edit(embed=error_embed)

@bot.command(name='test_submissions')
async def test_submissions_command(ctx, username: str):
    """Test what submission data is available for a user"""
    
    # Send loading message
    loading_embed = discord.Embed(
        title="🔍 Testing Submission Data Access...",
        description=f"Checking what data is available for **{username}**",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Test different data endpoints
        results = {}
        
        # Test 1: Recent submissions
        try:
            query = """
            query getRecentSubmissions($username: String!) {
                recentAcSubmissionList(username: $username, limit: 5) {
                    id
                    title
                    timestamp
                }
            }
            """
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://leetcode.com/graphql",
                    json={"query": query, "variables": {"username": username}},
                    headers={
                        "Content-Type": "application/json",
                        "Referer": "https://leetcode.com",
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                    }
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        submissions = data.get('data', {}).get('recentAcSubmissionList', [])
                        if submissions:
                            results["Recent Submissions"] = f"✅ Found {len(submissions)} recent submissions"
                        else:
                            results["Recent Submissions"] = "❌ No recent submissions available (likely private)"
                    else:
                        results["Recent Submissions"] = f"❌ API error (status {response.status})"
        except Exception as e:
            results["Recent Submissions"] = f"❌ Error: {str(e)[:30]}..."
        
        # Test 2: Submission calendar (for heatmap)
        try:
            profile_data = await LeetCodeAPI.fetch_user_profile(username)
            if profile_data and profile_data.get('matchedUser', {}).get('submissionCalendar'):
                results["Submission Calendar"] = "✅ Submission calendar available"
            else:
                results["Submission Calendar"] = "❌ Submission calendar not available"
        except Exception as e:
            results["Submission Calendar"] = f"❌ Error: {str(e)[:30]}..."
        
        # Test 3: Basic profile stats
        try:
            profile_data = await LeetCodeAPI.fetch_user_profile(username)
            if profile_data and profile_data.get('matchedUser'):
                results["Basic Profile"] = "✅ Basic profile stats available"
            else:
                results["Basic Profile"] = "❌ User not found"
        except Exception as e:
            results["Basic Profile"] = f"❌ Error: {str(e)[:30]}..."
        
        # Test 4: Contest data
        try:
            contest_data = await LeetCodeAPI.fetch_user_contest_rating(username)
            if contest_data and contest_data.get('userContestRanking'):
                results["Contest Data"] = "✅ Contest data available"
            else:
                results["Contest Data"] = "❌ No contest data available"
        except Exception as e:
            results["Contest Data"] = f"❌ Error: {str(e)[:30]}..."
        
        # Create results embed
        embed = discord.Embed(
            title=f"📊 Submission Data Test Results: {username}",
            color=0x5865f2
        )
        
        for test_name, result in results.items():
            if "✅" in result:
                color_emoji = "🟢"
            elif "❌" in result and "private" in result.lower():
                color_emoji = "🟡"
            else:
                color_emoji = "🔴"
            
            embed.add_field(name=f"{color_emoji} {test_name}", value=result, inline=False)
        
        # Add explanation
        explanation = (
            "**🔒 Privacy Impact:**\n"
            "🟢 = Data is publicly available\n"
            "🟡 = Data blocked by privacy settings\n"
            "🔴 = User not found or API error\n\n"
            "**Available Commands:**\n"
            "• `.recent_ac {username}` - Try to get recent submissions\n"
            "• `.stats {username}` - Get problem statistics\n"
            "• `.profile {username}` - Get basic profile info"
        )
        embed.add_field(name="💡 Understanding Results", value=explanation, inline=False)
        
        await message.edit(embed=embed)
        
    except Exception as e:
        print(f"Error testing submissions: {e}")
        error_embed = discord.Embed(
            title="❌ Error Testing Submissions",
            description="Could not test submission data access.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

# Leaderboard Views for interactive buttons
class LeaderboardView(discord.ui.View):
    def __init__(self, users_data, sort_by="total_solved"):
        super().__init__(timeout=300)  # 5 minutes timeout
        self.users_data = users_data
        self.sort_by = sort_by
        self.page = 0
        self.users_per_page = 10
    
    def get_sorted_data(self):
        if self.sort_by == "total_solved":
            return sorted(self.users_data, key=lambda x: x.get('total_solved', 0), reverse=True)
        elif self.sort_by == "contest_rating":
            return sorted(self.users_data, key=lambda x: x.get('contest_rating', 0), reverse=True)
        elif self.sort_by == "easy_solved":
            return sorted(self.users_data, key=lambda x: x.get('easy_solved', 0), reverse=True)
        elif self.sort_by == "medium_solved":
            return sorted(self.users_data, key=lambda x: x.get('medium_solved', 0), reverse=True)
        elif self.sort_by == "hard_solved":
            return sorted(self.users_data, key=lambda x: x.get('hard_solved', 0), reverse=True)
        else:
            return self.users_data
    
    def create_leaderboard_embed(self):
        sorted_data = self.get_sorted_data()
        start_idx = self.page * self.users_per_page
        end_idx = start_idx + self.users_per_page
        page_data = sorted_data[start_idx:end_idx]
        
        sort_labels = {
            "total_solved": "Total Problems Solved",
            "contest_rating": "Contest Rating",
            "easy_solved": "Easy Problems",
            "medium_solved": "Medium Problems", 
            "hard_solved": "Hard Problems"
        }
        
        embed = discord.Embed(
            title=f"🏆 LeetCode Leaderboard - {sort_labels[self.sort_by]}",
            color=0xffd700
        )
        
        leaderboard_text = ""
        for i, user in enumerate(page_data):
            rank = start_idx + i + 1
            username = user.get('username', 'Unknown')
            total_solved = user.get('total_solved', 0)
            rating = user.get('contest_rating', 0)
            easy = user.get('easy_solved', 0)
            medium = user.get('medium_solved', 0)
            hard = user.get('hard_solved', 0)
            
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
            
            if self.sort_by == "total_solved":
                leaderboard_text += f"{medal} **{username}** - {total_solved} problems\n"
                leaderboard_text += f"    🟢 {easy} | 🟡 {medium} | 🔴 {hard} | 🏆 {rating:.0f}\n\n"
            elif self.sort_by == "contest_rating":
                leaderboard_text += f"{medal} **{username}** - {rating:.0f} rating\n"
                leaderboard_text += f"    📊 {total_solved} total | 🟢 {easy} | 🟡 {medium} | 🔴 {hard}\n\n"
            else:
                value = user.get(self.sort_by, 0)
                leaderboard_text += f"{medal} **{username}** - {value}\n"
                leaderboard_text += f"    📊 {total_solved} total | 🏆 {rating:.0f} rating\n\n"
        
        embed.description = leaderboard_text or "No data available"
        
        total_pages = (len(sorted_data) + self.users_per_page - 1) // self.users_per_page
        embed.set_footer(text=f"Page {self.page + 1}/{total_pages} • {len(sorted_data)} users total")
        
        return embed
    
    @discord.ui.button(label='Total Solved', style=discord.ButtonStyle.primary, emoji='📊')
    async def sort_by_total(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.sort_by = "total_solved"
        self.page = 0
        embed = self.create_leaderboard_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label='Contest Rating', style=discord.ButtonStyle.primary, emoji='🏆')
    async def sort_by_rating(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.sort_by = "contest_rating"
        self.page = 0
        embed = self.create_leaderboard_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label='Easy', style=discord.ButtonStyle.success, emoji='🟢')
    async def sort_by_easy(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.sort_by = "easy_solved"
        self.page = 0
        embed = self.create_leaderboard_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label='Medium', style=discord.ButtonStyle.primary, emoji='🟡')
    async def sort_by_medium(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.sort_by = "medium_solved"
        self.page = 0
        embed = self.create_leaderboard_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label='Hard', style=discord.ButtonStyle.danger, emoji='🔴')
    async def sort_by_hard(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.sort_by = "hard_solved"
        self.page = 0
        embed = self.create_leaderboard_embed()
        await interaction.response.edit_message(embed=embed, view=self)
    
    @discord.ui.button(label='◀️', style=discord.ButtonStyle.secondary, row=1)
    async def previous_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.page > 0:
            self.page -= 1
            embed = self.create_leaderboard_embed()
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()
    
    @discord.ui.button(label='▶️', style=discord.ButtonStyle.secondary, row=1)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        total_pages = (len(self.users_data) + self.users_per_page - 1) // self.users_per_page
        if self.page < total_pages - 1:
            self.page += 1
            embed = self.create_leaderboard_embed()
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()

@bot.command(name='leaderboard')
async def leaderboard_command(ctx, *usernames):
    """Owner-only command to create a one-time leaderboard from specified usernames"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    if not usernames:
        embed = discord.Embed(
            title="ℹ️ Leaderboard Commands",
            description=(
                "**Option 1: One-time leaderboard**\n"
                "`.leaderboard user1 user2 user3 ...` - Create leaderboard from specified users\n\n"
                "**Option 2: Managed leaderboard (Recommended)**\n"
                "1. `.add_users user1 user2 user3 ...` - Add users to tracking list\n"
                "2. `.update_leaderboard` - Fetch fresh data for all tracked users\n"
                "3. `.show_leaderboard` - Display interactive leaderboard\n\n"
                "Use `.list_users` to see currently tracked users"
            ),
            color=0x5865f2
        )
        await ctx.send(embed=embed)
        return
    
    if len(usernames) > 50:
        embed = discord.Embed(
            title="❌ Too Many Users",
            description="Maximum 50 usernames allowed per leaderboard.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    # Send loading message
    loading_embed = discord.Embed(
        title="🔄 Creating Leaderboard...",
        description=f"Fetching data for {len(usernames)} users...",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    users_data = []
    failed_users = []
    
    # Fetch data for each user
    for i, username in enumerate(usernames):
        try:
            # Update loading message periodically
            if i % 5 == 0:
                progress_embed = discord.Embed(
                    title="🔄 Creating Leaderboard...",
                    description=f"Processing {username}... ({i+1}/{len(usernames)})",
                    color=0xffaa00
                )
                await message.edit(embed=progress_embed)
            
            profile_data = await LeetCodeAPI.fetch_user_profile(username)
            contest_data = await LeetCodeAPI.fetch_user_contest_rating(username)
            
            user_info = {
                'username': username,
                'total_solved': 0,
                'easy_solved': 0,
                'medium_solved': 0,
                'hard_solved': 0,
                'contest_rating': 0,
                'contests_attended': 0
            }
            
            # Parse problem solving stats
            if profile_data and profile_data.get("submitStats"):
                ac_stats = profile_data["submitStats"]["acSubmissionNum"]
                user_info['easy_solved'] = next((item["count"] for item in ac_stats if item["difficulty"] == "Easy"), 0)
                user_info['medium_solved'] = next((item["count"] for item in ac_stats if item["difficulty"] == "Medium"), 0)
                user_info['hard_solved'] = next((item["count"] for item in ac_stats if item["difficulty"] == "Hard"), 0)
                user_info['total_solved'] = user_info['easy_solved'] + user_info['medium_solved'] + user_info['hard_solved']
            
            # Parse contest stats
            if contest_data and contest_data.get("userContestRanking"):
                ranking = contest_data["userContestRanking"]
                user_info['contest_rating'] = ranking.get("rating", 0)
                user_info['contests_attended'] = ranking.get("attendedContestsCount", 0)
            
            users_data.append(user_info)
            
        except Exception as e:
            print(f"Error fetching data for {username}: {e}")
            failed_users.append(username)
            continue
    
    if not users_data:
        error_embed = discord.Embed(
            title="❌ No Valid Data",
            description="Could not fetch data for any of the provided usernames.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)
        return
    
    # Create interactive leaderboard
    view = LeaderboardView(users_data)
    embed = view.create_leaderboard_embed()
    
    if failed_users:
        embed.add_field(
            name="⚠️ Failed to fetch",
            value=", ".join(failed_users),
            inline=False
        )
    
    await message.edit(embed=embed, view=view)

@bot.command(name='add_users')
async def add_users_command(ctx, *usernames):
    """Owner-only command to add LeetCode usernames to the tracking list"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    if not usernames:
        embed = discord.Embed(
            title="❌ Invalid Usage",
            description="Please provide at least one LeetCode username.\nUsage: `.add_users username1 username2 username3 ...`",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    results = leaderboard_manager.add_users(list(usernames))
    
    embed = discord.Embed(
        title="📝 Users Management Result",
        color=0x00ff00 if results["added"] else 0xffaa00
    )
    
    if results["added"]:
        embed.add_field(
            name=f"✅ Added ({len(results['added'])})",
            value=", ".join(results["added"]),
            inline=False
        )
    
    if results["already_exists"]:
        embed.add_field(
            name=f"⚠️ Already Exists ({len(results['already_exists'])})",
            value=", ".join(results["already_exists"]),
            inline=False
        )
    
    embed.add_field(
        name="📊 Total Users",
        value=f"{leaderboard_manager.get_user_count()} users in tracking list",
        inline=False
    )
    
    await ctx.send(embed=embed)

@bot.command(name='remove_users')
async def remove_users_command(ctx, *usernames):
    """Owner-only command to remove LeetCode usernames from the tracking list"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    if not usernames:
        embed = discord.Embed(
            title="❌ Invalid Usage",
            description="Please provide at least one LeetCode username to remove.\nUsage: `.remove_users username1 username2 ...`",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    results = leaderboard_manager.remove_users(list(usernames))
    
    embed = discord.Embed(
        title="🗑️ Users Removal Result",
        color=0x00ff00 if results["removed"] else 0xffaa00
    )
    
    if results["removed"]:
        embed.add_field(
            name=f"✅ Removed ({len(results['removed'])})",
            value=", ".join(results["removed"]),
            inline=False
        )
    
    if results["not_found"]:
        embed.add_field(
            name=f"❌ Not Found ({len(results['not_found'])})",
            value=", ".join(results["not_found"]),
            inline=False
        )
    
    embed.add_field(
        name="📊 Total Users",
        value=f"{leaderboard_manager.get_user_count()} users remaining in tracking list",
        inline=False
    )
    
    await ctx.send(embed=embed)

@bot.command(name='list_users')
async def list_users_command(ctx):
    """Owner-only command to list all tracked LeetCode usernames"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    usernames = leaderboard_manager.get_all_usernames()
    
    if not usernames:
        embed = discord.Embed(
            title="📋 Tracked Users",
            description="No users are currently being tracked.\nUse `.add_users <usernames>` to add some!",
            color=0xffaa00
        )
        await ctx.send(embed=embed)
        return
    
    embed = discord.Embed(
        title="📋 Tracked Users",
        description=f"Currently tracking {len(usernames)} users:",
        color=0x5865f2
    )
    
    # Split into chunks of 20 for better display
    chunks = [usernames[i:i+20] for i in range(0, len(usernames), 20)]
    
    for i, chunk in enumerate(chunks):
        field_name = f"Users ({i*20 + 1}-{i*20 + len(chunk)})" if len(chunks) > 1 else "Users"
        embed.add_field(
            name=field_name,
            value=", ".join(chunk),
            inline=False
        )
    
    embed.set_footer(text="Use .update_leaderboard to fetch fresh data, then .show_leaderboard to display")
    
    await ctx.send(embed=embed)

@bot.command(name='update_leaderboard')
async def update_leaderboard_command(ctx):
    """Owner-only command to fetch fresh data for all tracked users"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    usernames = leaderboard_manager.get_all_usernames()
    
    if not usernames:
        embed = discord.Embed(
            title="❌ No Users to Update",
            description="No users are currently being tracked.\nUse `.add_users <usernames>` to add some first!",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    # Send loading message
    loading_embed = discord.Embed(
        title="🔄 Updating Leaderboard Data...",
        description=f"Fetching fresh data for {len(usernames)} users...",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    successful_updates = 0
    failed_updates = []
    
    # Fetch data for each user
    for i, username in enumerate(usernames):
        try:
            # Update loading message every 5 users
            if i % 5 == 0:
                progress_embed = discord.Embed(
                    title="🔄 Updating Leaderboard Data...",
                    description=f"Processing {username}... ({i+1}/{len(usernames)})",
                    color=0xffaa00
                )
                await message.edit(embed=progress_embed)
            
            profile_data = await LeetCodeAPI.fetch_user_profile(username)
            contest_data = await LeetCodeAPI.fetch_user_contest_rating(username)
            
            user_info = {
                'username': username,
                'total_solved': 0,
                'easy_solved': 0,
                'medium_solved': 0,
                'hard_solved': 0,
                'contest_rating': 0,
                'contests_attended': 0,
                'real_name': '',
                'location': '',
                'avatar_url': ''
            }
            
            # Parse profile data
            if profile_data:
                profile = profile_data.get("profile", {})
                user_info['real_name'] = profile.get("realName", "")
                user_info['location'] = profile.get("location", "")
                user_info['avatar_url'] = profile.get("userAvatar", "")
                
                # Parse problem solving stats
                if profile_data.get("submitStats"):
                    ac_stats = profile_data["submitStats"]["acSubmissionNum"]
                    user_info['easy_solved'] = next((item["count"] for item in ac_stats if item["difficulty"] == "Easy"), 0)
                    user_info['medium_solved'] = next((item["count"] for item in ac_stats if item["difficulty"] == "Medium"), 0)
                    user_info['hard_solved'] = next((item["count"] for item in ac_stats if item["difficulty"] == "Hard"), 0)
                    user_info['total_solved'] = user_info['easy_solved'] + user_info['medium_solved'] + user_info['hard_solved']
            
            # Parse contest data
            if contest_data and contest_data.get("userContestRanking"):
                ranking = contest_data["userContestRanking"]
                user_info['contest_rating'] = ranking.get("rating", 0)
                user_info['contests_attended'] = ranking.get("attendedContestsCount", 0)
            
            # Update the cached data
            leaderboard_manager.update_user_data(username, user_info)
            successful_updates += 1
            
        except Exception as e:
            print(f"Error updating data for {username}: {e}")
            failed_updates.append(username)
            continue
    
    # Send completion message
    completion_embed = discord.Embed(
        title="✅ Leaderboard Data Updated!",
        color=0x00ff00
    )
    
    completion_embed.add_field(
        name="📊 Update Summary",
        value=f"✅ Successfully updated: {successful_updates}\n❌ Failed updates: {len(failed_updates)}",
        inline=False
    )
    
    if failed_updates:
        completion_embed.add_field(
            name="⚠️ Failed Updates",
            value=", ".join(failed_updates),
            inline=False
        )
    
    ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
    completion_embed.set_footer(text=f"Updated at {ist_time.strftime('%Y-%m-%d %H:%M')} IST • Use .show_leaderboard to display results")
    
    await message.edit(embed=completion_embed)

@bot.command(name='show_leaderboard')
async def show_leaderboard_command(ctx):
    """Owner-only command to display leaderboard from cached data"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    usernames = leaderboard_manager.get_all_usernames()
    
    if not usernames:
        embed = discord.Embed(
            title="❌ No Users Available",
            description="No users are currently being tracked.\nUse `.add_users <usernames>` to add some first!",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    # Get cached data for all users
    users_data = []
    for username in usernames:
        cached_data = leaderboard_manager.get_user_data(username)
        if cached_data:  # Only include users with data
            users_data.append(cached_data)
    
    if not users_data:
        embed = discord.Embed(
            title="❌ No Data Available",
            description="No cached data found for tracked users.\nUse `.update_leaderboard` to fetch fresh data first!",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    # Create interactive leaderboard
    view = LeaderboardView(users_data)
    embed = view.create_leaderboard_embed()
    
    # Add update info to footer
    ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
    current_footer = embed.footer.text if embed.footer else ""
    embed.set_footer(text=f"{current_footer} • Cached data - use .update_leaderboard to refresh")
    
    await ctx.send(embed=embed, view=view)

@bot.command(name='clear_users')
async def clear_users_command(ctx):
    """Owner-only command to clear all tracked users"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    user_count = leaderboard_manager.get_user_count()
    
    if user_count == 0:
        embed = discord.Embed(
            title="ℹ️ No Users to Clear",
            description="No users are currently being tracked.",
            color=0x5865f2
        )
        await ctx.send(embed=embed)
        return
    
    # Confirmation embed
    confirm_embed = discord.Embed(
        title="⚠️ Confirm Clear All Users",
        description=f"This will remove all {user_count} tracked users and their cached data.\n\n**This action cannot be undone!**",
        color=0xff0000
    )
    
    # Create confirmation view
    class ConfirmView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=30)
        
        @discord.ui.button(label='✅ Confirm Clear', style=discord.ButtonStyle.danger)
        async def confirm_clear(self, interaction: discord.Interaction, button: discord.ui.Button):
            if interaction.user.id != ctx.author.id:
                await interaction.response.send_message("❌ Only the command user can confirm this action.", ephemeral=True)
                return
            
            leaderboard_manager.clear_all_data()
            
            success_embed = discord.Embed(
                title="✅ All Users Cleared",
                description="Successfully removed all tracked users and their data.",
                color=0x00ff00
            )
            await interaction.response.edit_message(embed=success_embed, view=None)
        
        @discord.ui.button(label='❌ Cancel', style=discord.ButtonStyle.secondary)
        async def cancel_clear(self, interaction: discord.Interaction, button: discord.ui.Button):
            if interaction.user.id != ctx.author.id:
                await interaction.response.send_message("❌ Only the command user can cancel this action.", ephemeral=True)
                return
            
            cancel_embed = discord.Embed(
                title="❌ Clear Cancelled",
                description="No users were removed.",
                color=0x5865f2
            )
            await interaction.response.edit_message(embed=cancel_embed, view=None)
    
    view = ConfirmView()
    await ctx.send(embed=confirm_embed, view=view)

@bot.command(name='heatmap')
async def heatmap_command(ctx, username: str = None, year: int = None):
    """Generate a GitHub-style heatmap for LeetCode submission consistency"""
    
    # If no username provided, try to get from registration
    if not username:
        discord_id = ctx.author.id
        if user_manager.is_registered(discord_id):
            username = user_manager.get_leetcode_username(discord_id)
        else:
            embed = discord.Embed(
                title="❌ Username Required",
                description="Please provide a LeetCode username or register with `.register <username>`\nUsage: `.heatmap <username> [year]`",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
    
    if year is None:
        year = datetime.now().year
    
    # Validate year
    current_year = datetime.now().year
    if year < 2018 or year > current_year:
        embed = discord.Embed(
            title="❌ Invalid Year",
            description=f"Please provide a year between 2018 and {current_year}",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    # Send loading message
    loading_embed = discord.Embed(
        title="🔄 Generating Heatmap...",
        description=f"Fetching submission data for **{username}** in {year}...",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Fetch submission calendar data
        submission_calendar = await LeetCodeAPI.fetch_user_submission_calendar(username, year)
        
        if not submission_calendar:
            error_embed = discord.Embed(
                title="❌ Error Fetching Data",
                description=f"Could not fetch submission data for **{username}** in {year}\nPlease check if the username is correct.",
                color=0xff0000
            )
            await message.edit(embed=error_embed)
            return
        
        # Generate heatmap
        heatmap_buffer = heatmap_generator.generate_submission_heatmap(
            submission_calendar, username, year
        )
        
        # Create success embed
        total_submissions = sum(submission_calendar.values())
        active_days = len([v for v in submission_calendar.values() if v > 0])
        
        success_embed = discord.Embed(
            title=f"📊 {username}'s LeetCode Activity Heatmap",
            description=f"**Year:** {year}\n**Total Submissions:** {total_submissions}\n**Active Days:** {active_days}",
            color=0x39d353
        )
        
        # Add the heatmap as an attachment
        file = discord.File(heatmap_buffer, filename=f"{username}_leetcode_heatmap_{year}.png")
        success_embed.set_image(url=f"attachment://{username}_leetcode_heatmap_{year}.png")
        
        await message.edit(embed=success_embed, attachments=[file])
        
    except Exception as e:
        print(f"Error generating heatmap: {e}")
        error_embed = discord.Embed(
            title="❌ Error Generating Heatmap",
            description="There was an error creating the heatmap. Please try again later.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

@bot.command(name='compare_heatmaps')
async def compare_heatmaps_command(ctx, month: int = None, year: int = None, *usernames):
    """Owner-only command to compare multiple users' heatmaps for a specific month"""
    
    # Check if user is bot owner
    OWNER_ID = int(os.getenv("OWNER_ID", "123456789012345678"))
    if ctx.author.id != OWNER_ID:
        embed = discord.Embed(
            title="❌ Access Denied",
            description="This command is restricted to the bot owner only.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    if month is None:
        month = datetime.now().month
    if year is None:
        year = datetime.now().year
    
    # Validate inputs
    if month < 1 or month > 12:
        embed = discord.Embed(
            title="❌ Invalid Month",
            description="Please provide a month between 1 and 12",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    current_year = datetime.now().year
    if year < 2018 or year > current_year:
        embed = discord.Embed(
            title="❌ Invalid Year",
            description=f"Please provide a year between 2018 and {current_year}",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    # If no usernames provided, use tracked users
    if not usernames:
        usernames = leaderboard_manager.get_all_usernames()
        if not usernames:
            embed = discord.Embed(
                title="❌ No Users Available",
                description="No users provided and no tracked users found.\nUsage: `.compare_heatmaps [month] [year] [username1] [username2] ...`\nOr add users with `.add_users` first.",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
    
    if len(usernames) > 10:
        embed = discord.Embed(
            title="❌ Too Many Users",
            description="Maximum 10 users allowed for comparison",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    # Send loading message
    loading_embed = discord.Embed(
        title="🔄 Generating Comparison...",
        description=f"Fetching submission data for {len(usernames)} users in {calendar.month_name[month]} {year}...",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        users_data = []
        failed_users = []
        
        # Fetch data for each user
        for i, username in enumerate(usernames):
            try:
                # Update loading message
                if i % 3 == 0:
                    progress_embed = discord.Embed(
                        title="🔄 Generating Comparison...",
                        description=f"Processing {username}... ({i+1}/{len(usernames)})",
                        color=0xffaa00
                    )
                    await message.edit(embed=progress_embed)
                
                submission_calendar = await LeetCodeAPI.fetch_user_submission_calendar(username, year)
                
                if submission_calendar:
                    users_data.append({
                        'username': username,
                        'submission_calendar': submission_calendar
                    })
                else:
                    failed_users.append(username)
                    
            except Exception as e:
                print(f"Error fetching data for {username}: {e}")
                failed_users.append(username)
                continue
        
        if not users_data:
            error_embed = discord.Embed(
                title="❌ No Valid Data",
                description="Could not fetch data for any of the provided usernames.",
                color=0xff0000
            )
            await message.edit(embed=error_embed)
            return
        
        # Generate comparison heatmap
        heatmap_buffer = heatmap_generator.generate_monthly_comparison(users_data, month, year)
        
        # Create success embed
        success_embed = discord.Embed(
            title=f"📊 LeetCode Activity Comparison - {calendar.month_name[month]} {year}",
            description=f"Comparing {len(users_data)} users' submission patterns",
            color=0x39d353
        )
        
        if failed_users:
            success_embed.add_field(
                name="⚠️ Failed to fetch data",
                value=", ".join(failed_users),
                inline=False
            )
        
        # Add the heatmap as an attachment
        file = discord.File(heatmap_buffer, filename=f"leetcode_comparison_{month}_{year}.png")
        success_embed.set_image(url=f"attachment://leetcode_comparison_{month}_{year}.png")
        
        await message.edit(embed=success_embed, attachments=[file])
        
    except Exception as e:
        print(f"Error generating comparison heatmap: {e}")
        error_embed = discord.Embed(
            title="❌ Error Generating Comparison",
            description="There was an error creating the comparison heatmap. Please try again later.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

@bot.command(name='consistency_stats')
async def consistency_stats_command(ctx, username: str = None, year: int = None):
    """Get detailed consistency statistics for a user"""
    
    # If no username provided, try to get from registration
    if not username:
        discord_id = ctx.author.id
        if user_manager.is_registered(discord_id):
            username = user_manager.get_leetcode_username(discord_id)
        else:
            embed = discord.Embed(
                title="❌ Username Required",
                description="Please provide a LeetCode username or register with `.register <username>`\nUsage: `.consistency_stats <username> [year]`",
                color=0xff0000
            )
            await ctx.send(embed=embed)
            return
    
    if year is None:
        year = datetime.now().year
    
    # Send loading message
    loading_embed = discord.Embed(
        title="🔄 Analyzing Consistency...",
        description=f"Fetching and analyzing submission data for **{username}** in {year}...",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Fetch submission calendar data
        submission_calendar = await LeetCodeAPI.fetch_user_submission_calendar(username, year)
        
        if not submission_calendar:
            error_embed = discord.Embed(
                title="❌ Error Fetching Data",
                description=f"Could not fetch submission data for **{username}** in {year}",
                color=0xff0000
            )
            await message.edit(embed=error_embed)
            return
        
        # Calculate detailed statistics
        total_submissions = sum(submission_calendar.values())
        active_days = len([v for v in submission_calendar.values() if v > 0])
        total_days = (datetime(year, 12, 31) - datetime(year, 1, 1)).days + 1
        
        # Calculate streaks
        max_streak = 0
        current_streak = 0
        temp_streak = 0
        
        start_date = datetime(year, 1, 1)
        today = datetime.now()
        
        for i in range(total_days):
            date = start_date + timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            
            if submission_calendar.get(date_str, 0) > 0:
                temp_streak += 1
                max_streak = max(max_streak, temp_streak)
                
                # Check if this contributes to current streak (up to today)
                if date <= today:
                    current_streak = temp_streak
            else:
                temp_streak = 0
                if date <= today:
                    current_streak = 0
        
        # Monthly breakdown
        monthly_stats = {}
        for month in range(1, 13):
            month_submissions = 0
            month_active_days = 0
            days_in_month = calendar.monthrange(year, month)[1]
            
            for day in range(1, days_in_month + 1):
                date_str = f"{year}-{month:02d}-{day:02d}"
                submissions = submission_calendar.get(date_str, 0)
                month_submissions += submissions
                if submissions > 0:
                    month_active_days += 1
            
            monthly_stats[month] = {
                'submissions': month_submissions,
                'active_days': month_active_days,
                'total_days': days_in_month
            }
        
        # Weekly patterns
        weekday_stats = {i: {'submissions': 0, 'active_days': 0} for i in range(7)}
        
        for date_str, submissions in submission_calendar.items():
            date = datetime.strptime(date_str, '%Y-%m-%d')
            weekday = date.weekday()  # 0=Monday, 6=Sunday
            weekday_stats[weekday]['submissions'] += submissions
            if submissions > 0:
                weekday_stats[weekday]['active_days'] += 1
        
        # Create detailed embed
        embed = discord.Embed(
            title=f"📈 {username}'s Consistency Analysis - {year}",
            color=0x5865f2
        )
        
        # Overall stats
        consistency_rate = (active_days / total_days) * 100
        avg_submissions_per_day = total_submissions / total_days
        avg_submissions_per_active_day = total_submissions / active_days if active_days > 0 else 0
        
        overall_stats = (
            f"**Total Submissions:** {total_submissions}\n"
            f"**Active Days:** {active_days}/{total_days} ({consistency_rate:.1f}%)\n"
            f"**Max Streak:** {max_streak} days\n"
            f"**Current Streak:** {current_streak} days\n"
            f"**Avg per Day:** {avg_submissions_per_day:.1f}\n"
            f"**Avg per Active Day:** {avg_submissions_per_active_day:.1f}"
        )
        embed.add_field(name="📊 Overall Statistics", value=overall_stats, inline=False)
        
        # Best and worst months
        best_month = max(monthly_stats.items(), key=lambda x: x[1]['submissions'])
        worst_month = min(monthly_stats.items(), key=lambda x: x[1]['submissions'])
        
        monthly_summary = (
            f"**Best Month:** {calendar.month_name[best_month[0]]} "
            f"({best_month[1]['submissions']} submissions, {best_month[1]['active_days']} active days)\n"
            f"**Least Active:** {calendar.month_name[worst_month[0]]} "
            f"({worst_month[1]['submissions']} submissions, {worst_month[1]['active_days']} active days)"
        )
        embed.add_field(name="📅 Monthly Highlights", value=monthly_summary, inline=False)
        
        # Weekly patterns
        weekday_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        most_active_weekday = max(weekday_stats.items(), key=lambda x: x[1]['submissions'])
        least_active_weekday = min(weekday_stats.items(), key=lambda x: x[1]['submissions'])
        
        weekly_summary = (
            f"**Most Active:** {weekday_names[most_active_weekday[0]]} "
            f"({most_active_weekday[1]['submissions']} submissions)\n"
            f"**Least Active:** {weekday_names[least_active_weekday[0]]} "
            f"({least_active_weekday[1]['submissions']} submissions)"
        )
        embed.add_field(name="📈 Weekly Patterns", value=weekly_summary, inline=False)
        
        embed.set_footer(text=f"💡 Use .heatmap {username} {year} to see the visual representation")
        
        await message.edit(embed=embed)
        
    except Exception as e:
        print(f"Error analyzing consistency: {e}")
        error_embed = discord.Embed(
            title="❌ Error Analyzing Data",
            description="There was an error analyzing the consistency data. Please try again later.",
            color=0xff0000
        )
        await message.edit(embed=error_embed)

@bot.command(name='whoami')
async def whoami(ctx):
    """Check your current registration and LeetCode profile"""
    discord_id = ctx.author.id
    
    if not user_manager.is_registered(discord_id):
        embed = discord.Embed(
            title="❌ Not Registered",
            description="You are not currently registered. Use `.register <username>` to get started!",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    leetcode_username = user_manager.get_leetcode_username(discord_id)
    
    # Send initial message
    loading_embed = discord.Embed(
        title="🔍 Fetching Profile...",
        description=f"Getting LeetCode data for **{leetcode_username}**",
        color=0xffaa00
    )
    message = await ctx.send(embed=loading_embed)
    
    try:
        # Fetch data from multiple sources
        profile_data = await LeetCodeAPI.fetch_user_profile(leetcode_username)
        contest_data = await LeetCodeAPI.fetch_user_contest_rating(leetcode_username)
        db_user_data = await db.get_user_data(leetcode_username)
        submission_stats = await db.get_user_total_submissions(leetcode_username)
        
        # Create comprehensive profile embed
        embed = discord.Embed(
            title="👤 Your LeetCode Profile",
            color=0x5865f2
        )
        
        # Basic info
        embed.add_field(
            name="🔗 Basic Information",
            value=f"**Discord:** {ctx.author.mention}\n**LeetCode:** [{leetcode_username}](https://leetcode.com/{leetcode_username})",
            inline=False
        )
        
        # Profile details
        if profile_data:
            profile = profile_data.get("profile", {})
            real_name = profile.get("realName")
            location = profile.get("location")
            avatar_url = profile.get("userAvatar")
            
            profile_info = ""
            if real_name:
                profile_info += f"**Name:** {real_name}\n"
            if location:
                profile_info += f"**Location:** {location}\n"
            
            if profile_info:
                embed.add_field(name="📋 Profile Details", value=profile_info, inline=True)
            
            if avatar_url:
                embed.set_thumbnail(url=avatar_url)
        
        # Problem solving statistics
        if profile_data and profile_data.get("submitStats"):
            ac_stats = profile_data["submitStats"]["acSubmissionNum"]
            total_stats = profile_data["submitStats"]["totalSubmissionNum"]
            
            # Parse difficulty stats
            easy_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Easy"), 0)
            medium_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Medium"), 0)
            hard_solved = next((item["count"] for item in ac_stats if item["difficulty"] == "Hard"), 0)
            total_solved = easy_solved + medium_solved + hard_solved
            
            easy_total = next((item["count"] for item in total_stats if item["difficulty"] == "Easy"), 0)
            medium_total = next((item["count"] for item in total_stats if item["difficulty"] == "Medium"), 0)
            hard_total = next((item["count"] for item in total_stats if item["difficulty"] == "Hard"), 0)
            
            problems_text = f"**Total Solved:** {total_solved}\n"
            problems_text += f"🟢 **Easy:** {easy_solved}\n"
            problems_text += f"🟡 **Medium:** {medium_solved}\n" 
            problems_text += f"🔴 **Hard:** {hard_solved}\n"
            
            embed.add_field(name="📊 Problems Solved", value=problems_text, inline=True)
        
        # Contest rating and stats
        contest_info = ""
        if contest_data and contest_data.get("userContestRanking"):
            ranking = contest_data["userContestRanking"]
            rating = ranking.get("rating", 0)
            attended = ranking.get("attendedContestsCount", 0)
            global_rank = ranking.get("globalRanking")
            top_percentage = ranking.get("topPercentage")
            badge = ranking.get("badge", {}).get("name") if ranking.get("badge") else None
            
            contest_info += f"**Rating:** {rating:.0f}\n"
            contest_info += f"**Contests:** {attended}\n"
            if global_rank:
                contest_info += f"**Global Rank:** {global_rank:,}\n"
            if top_percentage:
                contest_info += f"**Top:** {top_percentage:.1f}%\n"
            if badge:
                contest_info += f"**Badge:** {badge}\n"
        elif db_user_data:
            # Fallback to database data
            rating = db_user_data.get("rating", 0)
            attended = db_user_data.get("attendedContestsCount", 0)
            contest_info += f"**Rating:** {rating:.0f}\n"
            contest_info += f"**Contests:** {attended}\n"
        
        if contest_info:
            embed.add_field(name="🏆 Contest Stats", value=contest_info, inline=True)
        
        # Badges
        if profile_data and profile_data.get("badges"):
            badges = profile_data["badges"]
            if badges:
                badge_text = ""
                for badge in badges[:5]:  # Show first 5 badges
                    badge_text += f"🏅 {badge['displayName']}\n"
                if len(badges) > 5:
                    badge_text += f"... and {len(badges) - 5} more!"
                
                embed.add_field(name="🏅 Badges", value=badge_text, inline=False)
        
        # Database statistics
        if submission_stats:
            db_stats = f"**Submissions in DB:** {submission_stats.get('total_submissions', 0)}\n"
            db_stats += f"**Contests Tracked:** {submission_stats.get('contests_participated', 0)}"
            embed.add_field(name="📈 Tracking Stats", value=db_stats, inline=True)
        
        # Recent contest history
        if contest_data and contest_data.get("userContestRankingHistory"):
            history = contest_data["userContestRankingHistory"][:3]  # Last 3 contests
            if history:
                history_text = ""
                for contest in history:
                    if contest.get("attended"):
                        title = contest.get("contest", {}).get("title", "Unknown Contest")
                        rating = contest.get("rating", 0)
                        rank = contest.get("ranking", 0)
                        solved = contest.get("problemsSolved", 0)
                        total = contest.get("totalProblems", 4)
                        
                        history_text += f"🏆 **{title}**\n"
                        history_text += f"   Rating: {rating:.0f} | Rank: {rank:,} | Solved: {solved}/{total}\n\n"
                
                if history_text:
                    embed.add_field(name="📈 Recent Contests", value=history_text, inline=False)
        
        # Footer with last update
        ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
        embed.set_footer(text=f"Data fetched at {ist_time.strftime('%Y-%m-%d %H:%M')} IST")
        
        await message.edit(embed=embed)
        
    except Exception as e:
        print(f"Error in whoami command: {e}")
        error_embed = discord.Embed(
            title="❌ Error Fetching Profile",
            description=f"Could not fetch complete profile data for **{leetcode_username}**\nSome data may be unavailable.",
            color=0xff0000
        )
        error_embed.add_field(
            name="Basic Info",
            value=f"**Discord:** {ctx.author.mention}\n**LeetCode:** [{leetcode_username}](https://leetcode.com/{leetcode_username})",
            inline=False
        )
        await message.edit(embed=error_embed)

@bot.command(name='attendance')
async def attendance_command(ctx, action: str = "today", user_mention: str = None):
    """
    View attendance information
    Usage: /attendance today - Show today's contest attendance
    Usage: /attendance [user] - Show attendance history for a user
    """
    if action == "today":
        await show_todays_attendance(ctx)
    else:
        target_user = action
        if user_mention:
            target_user = user_mention
        await show_user_attendance(ctx, target_user)

async def show_todays_attendance(ctx):
    latest_contest = await db.get_latest_contest()
    if not latest_contest:
        embed = discord.Embed(
            title="❌ No Contest Data",
            description="Could not fetch latest contest information from database.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    contest_name = latest_contest.get('titleSlug', 'Unknown Contest')
    contest_title = latest_contest.get('title', 'Unknown Contest')
    start_time = latest_contest.get('startTime')
    
    participants = []
    all_users = user_manager.get_all_users()
    
    for discord_id, user_data in all_users.items():
        leetcode_username = user_data["leetcode_username"]
        record = await db.get_user_contest_record(leetcode_username, contest_name)
        
        if record:
            user = bot.get_user(discord_id)
            participants.append({
                'discord_user': user.display_name if user else 'Unknown',
                'leetcode_user': leetcode_username,
                'rank': record.get('rank', 'N/A'),
                'score': record.get('score', 'N/A'),
                'finish_time': record.get('finish_time')
            })
    
    participants.sort(key=lambda x: x['rank'] if isinstance(x['rank'], int) else float('inf'))
    
    embed = discord.Embed(
        title=f"📊 Today's Contest Attendance",
        description=f"**{contest_title}**",
        color=0x0099ff
    )
    
    if start_time:
        timestamp = int(start_time.timestamp()) if hasattr(start_time, 'timestamp') else 0
        embed.add_field(name="Contest Time", value=f"<t:{timestamp}:F>", inline=False)
    
    if participants:
        attendance_text = ""
        for i, p in enumerate(participants[:10]):  # Show top 10
            medal = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "🏆"
            attendance_text += f"{medal} **{p['discord_user']}** ({p['leetcode_user']})\n"
            attendance_text += f"   Rank: {p['rank']} | Score: {p['score']}\n\n"
        
        if len(participants) > 10:
            attendance_text += f"... and {len(participants) - 10} more participants!"
        
        embed.add_field(name=f"Participants ({len(participants)})", value=attendance_text, inline=False)
    else:
        embed.add_field(
            name="Participants", 
            value="No registered users found in this contest 😔\nUse `.register <username>` to start tracking!", 
            inline=False
        )
    
    await ctx.send(embed=embed)

async def show_user_attendance(ctx, user_identifier):
    leetcode_username = None
    discord_user = None
    
    if user_identifier.startswith('<@') and user_identifier.endswith('>'):
        user_id = int(user_identifier.strip('<@!>'))
        leetcode_username = user_manager.get_leetcode_username(user_id)
        discord_user = bot.get_user(user_id)
    else:
        discord_id = user_manager.get_discord_id_by_leetcode(user_identifier)
        if discord_id:
            leetcode_username = user_identifier
            discord_user = bot.get_user(discord_id)
    
    if not leetcode_username:
        embed = discord.Embed(
            title="❌ User Not Found",
            description=f"User **{user_identifier}** not found or not registered.\nUse `.register <username>` to register.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    recent_contests = await db.get_user_recent_contests(leetcode_username, limit=5)
    
    embed = discord.Embed(
        title=f"📈 Attendance History",
        description=f"**{discord_user.display_name if discord_user else 'Unknown'}** ({leetcode_username})",
        color=0x9932cc
    )
    
    if recent_contests:
        history_text = ""
        for contest in recent_contests:
            contest_info = await db.get_contest_by_name(contest.get('contest_name', ''))
            contest_title = contest_info.get('title', contest.get('contest_name', 'Unknown')) if contest_info else contest.get('contest_name', 'Unknown')
            
            rank = contest.get('rank', 'N/A')
            score = contest.get('score', 'N/A')
            finish_time = contest.get('finish_time')
            
            history_text += f"🏆 **{contest_title}**\n"
            history_text += f"   Rank: {rank} | Score: {score}\n"
            if finish_time and hasattr(finish_time, 'strftime'):
                history_text += f"   Date: {finish_time.strftime('%Y-%m-%d')}\n"
            history_text += "\n"
        
        embed.add_field(name="Recent Contests", value=history_text, inline=False)
    else:
        embed.add_field(
            name="Recent Contests", 
            value="No recent contest participation found 😔", 
            inline=False
        )
    
    await ctx.send(embed=embed)

@bot.command(name='contest')
async def contest_command(ctx, action: str = "next"):
    """Show contest information"""
    if action == "next":
        next_contest_time = await db.get_next_contest_time()
        if next_contest_time:
            timestamp = int(next_contest_time.timestamp())
            embed = discord.Embed(
                title="⏰ Next Contest",
                description=f"Next LeetCode Weekly Contest\n<t:{timestamp}:F>\n<t:{timestamp}:R>",
                color=0xff6b35
            )
            embed.set_footer(text="💡 Don't forget to register with .register to track your participation!")
        else:
            embed = discord.Embed(
                title="❌ Error",
                description="Could not determine next contest time.",
                color=0xff0000
            )
        await ctx.send(embed=embed)

@bot.command(name='solved')
async def solved_command(ctx, user_mention: str = None):
    if not user_mention:
        user_mention = f"<@{ctx.author.id}>"
    
    if user_mention.startswith('<@') and user_mention.endswith('>'):
        user_id = int(user_mention.strip('<@!>'))
        leetcode_username = user_manager.get_leetcode_username(user_id)
        discord_user = bot.get_user(user_id)
    else:
        discord_user = ctx.author
        leetcode_username = user_manager.get_leetcode_username(ctx.author.id)
    
    if not leetcode_username:
        embed = discord.Embed(
            title="❌ Not Registered",
            description=f"{discord_user.display_name if discord_user else 'User'} is not registered.\nUse `.register <username>` to get started!",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    latest_contest = await db.get_latest_contest()
    if not latest_contest:
        embed = discord.Embed(
            title="❌ No Contest Data",
            description="Could not fetch latest contest information.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
        return
    
    contest_name = latest_contest.get('titleSlug')
    record = await db.get_user_contest_record(leetcode_username, contest_name)
    
    embed = discord.Embed(
        title="🧮 Latest Contest Performance",
        color=0x00ff87
    )
    
    if record:
        score = record.get('score', 0)
        rank = record.get('rank', 'N/A')
        finish_time = record.get('finish_time')
        
        embed.add_field(
            name=f"{discord_user.display_name if discord_user else 'User'} ({leetcode_username})",
            value=f"**Contest:** {latest_contest.get('title', 'Unknown')}\n**Score:** {score}\n**Rank:** {rank}",
            inline=False
        )
        
        if finish_time and hasattr(finish_time, 'timestamp'):
            timestamp = int(finish_time.timestamp())
            embed.add_field(name="Finished At", value=f"<t:{timestamp}:F>", inline=False)
    else:
        embed.add_field(
            name=f"{discord_user.display_name if discord_user else 'User'} ({leetcode_username})",
            value=f"Did not participate in **{latest_contest.get('title', 'the latest contest')}** 😔",
            inline=False
        )
    
    await ctx.send(embed=embed)

@bot.command(name='botstats')
async def bot_stats_command(ctx):
    """Show bot statistics"""
    registered_count = user_manager.get_registered_count()
    
    embed = discord.Embed(
        title="📊 Bot Statistics",
        color=0x7289da
    )
    
    embed.add_field(name="Registered Users", value=str(registered_count), inline=True)
    embed.add_field(name="Servers", value=str(len(bot.guilds)), inline=True)
    embed.add_field(name="Database Status", value="🟢 Connected" if db.connected else "🔴 Disconnected", inline=True)
    
    # Get recent registrations
    recent = user_manager.get_recent_registrations(days=7)
    embed.add_field(name="New Users (7 days)", value=str(len(recent)), inline=True)
    
    await ctx.send(embed=embed)

@bot.command(name='setsummary')
@commands.has_permissions(administrator=True)
async def set_summary_channel(ctx):
    global SUMMARY_CHANNEL_ID
    SUMMARY_CHANNEL_ID = ctx.channel.id
    
    embed = discord.Embed(
        title="✅ Summary Channel Set",
        description=f"Weekly summaries will be posted in {ctx.channel.mention} every Sunday at 10 AM IST",
        color=0x00ff00
    )
    await ctx.send(embed=embed)

@tasks.loop(time=datetime.strptime(SUMMARY_TIME, "%H:%M").time())
async def weekly_summary():
    """Post weekly summary every Sunday at 10 AM IST"""
    # Convert IST to check day
    ist_now = datetime.now(pytz.timezone('Asia/Kolkata'))
    if ist_now.weekday() != 6:  # 6 = Sunday
        return
    
    if not SUMMARY_CHANNEL_ID:
        return
    
    channel = bot.get_channel(SUMMARY_CHANNEL_ID)
    if not channel:
        return
    
    summary_data = await db.get_weekly_summary_data()
    registered_count = user_manager.get_registered_count()
    recent_registrations = user_manager.get_recent_registrations(days=7)
    
    ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
    embed = discord.Embed(
        title="📊 Weekly LeetCode Summary",
        description="Here's this week's contest participation summary!",
        color=0x7289da,
        timestamp=ist_time
    )
    
    embed.add_field(name="Total Registered Users", value=str(registered_count), inline=True)
    embed.add_field(name="New Registrations", value=str(len(recent_registrations)), inline=True)
    embed.add_field(name="Recent Contests", value=str(summary_data.get('total_contests', 0)), inline=True)
    
    if recent_registrations:
        new_users_text = "\n".join([f"• {r['leetcode_username']}" for r in recent_registrations[:5]])
        if len(recent_registrations) > 5:
            new_users_text += f"\n... and {len(recent_registrations) - 5} more!"
        embed.add_field(name="Welcome New Users! 🎉", value=new_users_text, inline=False)
    
    embed.set_footer(text="Keep coding and good luck in the next contest! 🚀")
    
    await channel.send(embed=embed)

@bot.command(name='help')
async def help_command(ctx):
    """Show help information for LeetCode tracking commands"""
    embed = discord.Embed(
        title="🤖 Enhanced LeetCode Profile & Analytics Bot",
        description="Complete LeetCode tracking with advanced analytics and class insights",
        color=0x5865f2
    )
    
    # Profile Commands
    embed.add_field(
        name="👤 Profile Commands",
        value=(
            "`.profile <username>` - Get detailed LeetCode profile for any user\n"
            "`.whoami` - Check your registered LeetCode profile\n"
            "`.register <username>` - Register your LeetCode username\n"
            "`.unregister` - Remove your registration"
        ),
        inline=False
    )
    
    # Enhanced Analytics Commands
    embed.add_field(
        name="📊 Enhanced Analytics & Progress",
        value=(
            "`.progress [days]` - Show detailed daily progress (default: 30 days)\n"
            "`.heatmap [year]` - Generate comprehensive heatmap with weekly analysis\n"
            "`.skillprofile [username]` - Complete skill assessment and recommendations\n"
            "`.classanalytics` - Class-wide performance analysis\n"
            "`.sync` - Manually sync data to Supabase database"
        ),
        inline=False
    )
    
    # Legacy Heatmap Commands
    embed.add_field(
        name="🔥 Legacy Heatmap Commands",
        value=(
            "`.consistency_stats [username] [year]` - Get detailed consistency statistics\n"
            "`.compare_heatmaps [month] [year] [users...]` - Compare multiple users (Owner only)"
        ),
        inline=False
    )
    
    # Leaderboard Commands
    embed.add_field(
        name="🏆 Leaderboard Management (Owner Only)",
        value=(
            "**Managed Leaderboard System:**\n"
            "`.add_users <user1> <user2> ...` - Add users to tracking list\n"
            "`.remove_users <user1> <user2> ...` - Remove users from list\n"
            "`.list_users` - Show all tracked users\n"
            "`.update_leaderboard` - Fetch fresh data for all users\n"
            "`.show_leaderboard` - Display interactive leaderboard\n\n"
            "**One-time Leaderboard:**\n"
            "`.leaderboard <user1> <user2> ...` - Create instant leaderboard"
        ),
        inline=False
    )
    
    # Bot Information Commands
    embed.add_field(
        name="🔧 Bot Information",
        value=(
            "`.stats` - Show bot statistics\n"
            "`.ping` - Check bot latency\n"
            "`.help` - Show this help message"
        ),
        inline=False
    )
    
    # Additional Info
    embed.add_field(
        name="💡 New Enhanced Features",
        value=(
            "🆕 **Comprehensive Progress Tracking** with daily/weekly analysis!\n"
            "🆕 **Enhanced Heatmaps** with difficulty distribution & trends!\n"
            "🆕 **Skill Profiling** with personalized recommendations!\n"
            "🆕 **Class Analytics** for group performance insights!\n"
            "🆕 **Supabase Integration** with real-time sync!"
        ),
        inline=False
    )
    
    # Current time in IST
    ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
    embed.set_footer(text=f"Enhanced Bot v2.0 • {ist_time.strftime('%Y-%m-%d %H:%M')} IST")
    
    await ctx.send(embed=embed)

# Error handling
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    elif isinstance(error, commands.MissingRequiredArgument):
        embed = discord.Embed(
            title="❌ Missing Argument",
            description=f"Please provide all required arguments.\nUse `.help` for command usage.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
    elif isinstance(error, commands.MissingPermissions):
        embed = discord.Embed(
            title="❌ Permission Denied",
            description="You don't have permission to use this command.",
            color=0xff0000
        )
        await ctx.send(embed=embed)
    else:
        print(f"Unexpected error: {error}")
        embed = discord.Embed(
            title="❌ Unexpected Error",
            description="An unexpected error occurred. Please try again later.",
            color=0xff0000
        )
        await ctx.send(embed=embed)

TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)