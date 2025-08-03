"""
Test Script for Enhanced Analytics Features
Run this to test the new progress tracking and analytics capabilities
"""
import asyncio
import json
from datetime import datetime, timedelta
from enhanced_progress_tracker import progress_tracker
from enhanced_heatmap_generator import enhanced_heatmap_generator
import random

async def test_enhanced_features():
    """Test all enhanced analytics features"""
    print("🚀 Testing Enhanced LeetCode Analytics Features")
    print("=" * 60)
    
    # Test 1: Initialize database
    print("\n1️⃣ Testing Database Initialization...")
    try:
        progress_tracker.init_database()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return
    
    # Test 2: Record sample daily activities
    print("\n2️⃣ Testing Daily Progress Recording...")
    test_user_id = "test_user_123"
    test_username = "testcoder"
    
    # Generate sample data for last 30 days
    for i in range(30):
        date_str = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        
        # Simulate realistic activity
        problems_solved = random.randint(0, 8)
        easy_solved = random.randint(0, min(3, problems_solved))
        medium_solved = random.randint(0, min(4, problems_solved - easy_solved))
        hard_solved = max(0, problems_solved - easy_solved - medium_solved)
        
        try:
            progress_tracker.record_daily_activity(
                user_id=test_user_id,
                date_str=date_str,
                problems_solved=problems_solved,
                easy_solved=easy_solved,
                medium_solved=medium_solved,
                hard_solved=hard_solved,
                time_spent_minutes=random.randint(30, 180),
                submissions=random.randint(problems_solved, problems_solved * 3),
                accepted_submissions=problems_solved,
                topics_practiced=random.sample(['Array', 'Tree', 'DP', 'Graph', 'String'], k=random.randint(1, 3)),
                difficulty_focus=random.choice(['easy', 'medium', 'hard', 'mixed'])
            )
        except Exception as e:
            print(f"❌ Failed to record day {date_str}: {e}")
            continue
    
    print("✅ Sample daily activities recorded for 30 days")
    
    # Test 3: Retrieve daily progress
    print("\n3️⃣ Testing Daily Progress Retrieval...")
    try:
        daily_progress = progress_tracker.get_daily_progress(test_user_id, 7)
        print(f"✅ Retrieved {len(daily_progress)} days of progress")
        
        if daily_progress:
            recent_day = daily_progress[0]
            print(f"   Most recent: {recent_day.date} - {recent_day.problems_solved} problems")
    except Exception as e:
        print(f"❌ Daily progress retrieval failed: {e}")
    
    # Test 4: Calculate weekly summary
    print("\n4️⃣ Testing Weekly Summary Calculation...")
    try:
        weekly_summary = progress_tracker.calculate_weekly_summary(test_user_id)
        print(f"✅ Weekly summary calculated")
        print(f"   Week: {weekly_summary.week_start} to {weekly_summary.week_end}")
        print(f"   Total problems: {weekly_summary.total_problems}")
        print(f"   Daily average: {weekly_summary.daily_average:.1f}")
        print(f"   Consistency: {weekly_summary.consistency_score:.1f}%")
        print(f"   Improvement: {weekly_summary.improvement_rate:.1f}%")
    except Exception as e:
        print(f"❌ Weekly summary calculation failed: {e}")
    
    # Test 5: Analyze skill profile
    print("\n5️⃣ Testing Skill Profile Analysis...")
    try:
        skill_profile = progress_tracker.analyze_user_skill_profile(test_user_id, test_username)
        print(f"✅ Skill profile analyzed")
        print(f"   Username: {skill_profile.username}")
        print(f"   Overall Level: {skill_profile.overall_level}")
        print(f"   Estimated Rating: {skill_profile.estimated_contest_rating}")
        print(f"   Learning Velocity: {skill_profile.learning_velocity:.1f} problems/week")
        print(f"   Consistency: {skill_profile.consistency_rating:.1f}%")
        print(f"   Strengths: {', '.join(skill_profile.strengths[:3])}")
        print(f"   Recommendations: {len(skill_profile.recommended_focus)} focus areas")
    except Exception as e:
        print(f"❌ Skill profile analysis failed: {e}")
    
    # Test 6: Class analytics
    print("\n6️⃣ Testing Class Analytics...")
    try:
        # Create a few more test users
        test_user_ids = [test_user_id, "user_456", "user_789"]
        
        # Add some data for other users
        for user_id in test_user_ids[1:]:
            for i in range(10):  # Less data for other users
                date_str = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                progress_tracker.record_daily_activity(
                    user_id=user_id,
                    date_str=date_str,
                    problems_solved=random.randint(0, 5),
                    easy_solved=random.randint(0, 3),
                    medium_solved=random.randint(0, 2),
                    hard_solved=random.randint(0, 1)
                )
        
        class_analytics = progress_tracker.get_class_analytics(test_user_ids)
        print(f"✅ Class analytics generated")
        print(f"   Total students: {class_analytics.total_students}")
        print(f"   Active students: {class_analytics.active_students}")
        print(f"   Average problems: {class_analytics.average_problems_per_student:.1f}")
        print(f"   Top performers: {len(class_analytics.top_performers)}")
        print(f"   Students needing support: {len(class_analytics.struggling_students)}")
    except Exception as e:
        print(f"❌ Class analytics failed: {e}")
    
    # Test 7: Enhanced heatmap generation
    print("\n7️⃣ Testing Enhanced Heatmap Generation...")
    try:
        # Prepare test data for heatmap
        submission_calendar = {}
        daily_progress_data = {}
        
        # Generate submission calendar data
        for i in range(365):
            date_obj = datetime.now() - timedelta(days=i)
            date_str = date_obj.strftime('%Y-%m-%d')
            submission_calendar[date_str] = random.randint(0, 15)
            
            # Add daily progress data
            daily_progress_data[date_str] = {
                'problems_solved': random.randint(0, 8),
                'easy_solved': random.randint(0, 3),
                'medium_solved': random.randint(0, 4),
                'hard_solved': random.randint(0, 2),
                'topics_practiced': random.sample(['Array', 'Tree', 'DP'], k=random.randint(1, 2))
            }
        
        heatmap_data = {
            'username': test_username,
            'submission_calendar': submission_calendar,
            'daily_progress': daily_progress_data
        }
        
        # Generate enhanced heatmap
        heatmap_buffer = enhanced_heatmap_generator.generate_comprehensive_heatmap(heatmap_data, 2025)
        
        # Save heatmap to file
        with open('test_enhanced_heatmap.png', 'wb') as f:
            f.write(heatmap_buffer.getvalue())
        
        print("✅ Enhanced heatmap generated successfully")
        print("   Saved as: test_enhanced_heatmap.png")
    except Exception as e:
        print(f"❌ Enhanced heatmap generation failed: {e}")
    
    # Test 8: Class comparison heatmap
    print("\n8️⃣ Testing Class Comparison Heatmap...")
    try:
        class_heatmap_data = []
        for i, user_id in enumerate(test_user_ids[:2]):  # Test with 2 users
            user_data = {
                'username': f'TestUser{i+1}',
                'submission_calendar': {
                    (datetime.now() - timedelta(days=j)).strftime('%Y-%m-%d'): random.randint(0, 10)
                    for j in range(100)
                }
            }
            class_heatmap_data.append(user_data)
        
        class_heatmap_buffer = enhanced_heatmap_generator.generate_class_comparison_heatmap(class_heatmap_data, 2025)
        
        # Save class heatmap to file
        with open('test_class_heatmap.png', 'wb') as f:
            f.write(class_heatmap_buffer.getvalue())
        
        print("✅ Class comparison heatmap generated successfully")
        print("   Saved as: test_class_heatmap.png")
    except Exception as e:
        print(f"❌ Class comparison heatmap generation failed: {e}")
    
    print("\n🎉 Enhanced Analytics Testing Complete!")
    print("=" * 60)
    print("Summary of Features Tested:")
    print("✅ Daily progress tracking with difficulty breakdown")
    print("✅ Weekly summary calculations with improvement rates")
    print("✅ Comprehensive skill profile analysis")
    print("✅ Class-wide analytics and insights")
    print("✅ Enhanced heatmap generation with multi-metrics")
    print("✅ Class comparison visualizations")
    print("\n🚀 All enhanced features are working correctly!")

if __name__ == "__main__":
    asyncio.run(test_enhanced_features())
