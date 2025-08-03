"""
Enhanced Heatmap Generator with Daily/Weekly Analysis
Provides comprehensive visualization of progress, streaks, and class analytics
"""
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
import numpy as np
import pandas as pd
from datetime import datetime, timedelta, date
import calendar
import io
import pytz
from typing import Dict, List, Optional, Tuple
import json
from collections import defaultdict, Counter

class EnhancedHeatmapGenerator:
    def __init__(self):
        self.colors = {
            0: '#0d1117',    # No activity - dark
            1: '#0e4429',    # Light green
            2: '#006d32',    # Medium green  
            3: '#26a641',    # Bright green
            4: '#39d353',    # Very bright green
            5: '#00ff00'     # Exceptional activity
        }
        
        self.difficulty_colors = {
            'easy': '#00ff00',     # Green
            'medium': '#ffa500',   # Orange  
            'hard': '#ff0000'      # Red
        }
    
    def generate_comprehensive_heatmap(self, user_data: dict, year: int = None) -> io.BytesIO:
        """
        Generate comprehensive heatmap with daily counts, weekly summaries, and analysis
        """
        if year is None:
            year = datetime.now().year
        
        fig = plt.figure(figsize=(20, 12))
        
        # Create subplot layout
        gs = fig.add_gridspec(4, 3, height_ratios=[3, 1, 1, 1], width_ratios=[3, 1, 1])
        
        # Main heatmap
        ax_main = fig.add_subplot(gs[0, :])
        
        # Weekly summary
        ax_weekly = fig.add_subplot(gs[1, :])
        
        # Daily statistics
        ax_daily_stats = fig.add_subplot(gs[2, 0])
        
        # Difficulty distribution
        ax_difficulty = fig.add_subplot(gs[2, 1])
        
        # Progress trend
        ax_trend = fig.add_subplot(gs[2, 2])
        
        # Weekly consistency
        ax_consistency = fig.add_subplot(gs[3, :])
        
        fig.patch.set_facecolor('#0d1117')
        
        username = user_data.get('username', 'Unknown')
        submission_calendar = user_data.get('submission_calendar', {})
        daily_progress = user_data.get('daily_progress', {})
        
        # 1. MAIN YEARLY HEATMAP
        self._draw_yearly_heatmap(ax_main, submission_calendar, username, year)
        
        # 2. WEEKLY SUMMARY BAR CHART
        self._draw_weekly_summary(ax_weekly, daily_progress, year)
        
        # 3. DAILY STATISTICS
        self._draw_daily_statistics(ax_daily_stats, daily_progress, year)
        
        # 4. DIFFICULTY DISTRIBUTION
        self._draw_difficulty_distribution(ax_difficulty, daily_progress, year)
        
        # 5. PROGRESS TREND
        self._draw_progress_trend(ax_trend, daily_progress, year)
        
        # 6. WEEKLY CONSISTENCY PATTERN
        self._draw_weekly_consistency(ax_consistency, daily_progress, year)
        
        plt.tight_layout()
        
        # Save to BytesIO
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight', 
                   facecolor='#0d1117', edgecolor='none')
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _draw_yearly_heatmap(self, ax, submission_calendar: dict, username: str, year: int):
        """Draw the main yearly heatmap with enhanced details"""
        ax.set_facecolor('#0d1117')
        
        # Generate all dates for the year
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31)
        
        # Find the Monday of the week containing start_date
        days_to_monday = start_date.weekday()
        calendar_start = start_date - timedelta(days=days_to_monday)
        
        # Calculate number of weeks needed
        total_days = (end_date - calendar_start).days + 1
        weeks = (total_days + 6) // 7
        
        # Create the heatmap grid
        heatmap_data = np.zeros((7, weeks))
        
        current_date = calendar_start
        for week in range(weeks):
            for day in range(7):
                if current_date.year == year:
                    date_str = current_date.strftime('%Y-%m-%d')
                    submission_count = submission_calendar.get(date_str, 0)
                    
                    # Enhanced intensity mapping (0-5)
                    if submission_count == 0:
                        intensity = 0
                    elif submission_count <= 1:
                        intensity = 1
                    elif submission_count <= 3:
                        intensity = 2
                    elif submission_count <= 7:
                        intensity = 3
                    elif submission_count <= 15:
                        intensity = 4
                    else:
                        intensity = 5
                    
                    heatmap_data[day, week] = intensity
                
                current_date += timedelta(days=1)
        
        # Draw the heatmap with enhanced styling
        for week in range(weeks):
            for day in range(7):
                intensity = int(heatmap_data[day, week])
                color = self.colors[intensity]
                
                # Add glow effect for high activity
                alpha = 0.3 if intensity >= 4 else 1.0
                
                rect = patches.Rectangle((week, 6-day), 1, 1, 
                                       linewidth=1, edgecolor='#21262d', 
                                       facecolor=color, alpha=alpha)
                ax.add_patch(rect)
                
                # Add text for high activity days
                if intensity >= 4:
                    submission_count = 0
                    check_date = calendar_start + timedelta(days=week*7 + day)
                    if check_date.year == year:
                        date_str = check_date.strftime('%Y-%m-%d')
                        submission_count = submission_calendar.get(date_str, 0)
                    
                    if submission_count > 0:
                        ax.text(week + 0.5, 6-day + 0.5, str(submission_count),
                               ha='center', va='center', fontsize=8, 
                               color='white', weight='bold')
        
        # Enhanced title with detailed statistics
        total_submissions = sum(submission_calendar.values())
        active_days = len([v for v in submission_calendar.values() if v > 0])
        max_streak = self._calculate_max_streak(submission_calendar, year)
        current_streak = self._calculate_current_streak(submission_calendar, year)
        avg_daily = total_submissions / 365 if total_submissions > 0 else 0
        
        ax.set_title(f'{username}\'s LeetCode Activity - {year}\n'
                    f'🔥 {total_submissions} total submissions • ⭐ {active_days} active days • '
                    f'🔥 Max streak: {max_streak} days • 📈 Current: {current_streak} days • '
                    f'📊 Avg: {avg_daily:.1f}/day',
                    fontsize=16, color='#f0f6fc', pad=20, weight='bold')
        
        # Add month labels with better spacing
        month_positions = []
        current_date = datetime(year, 1, 1)
        for month in range(1, 13):
            month_start = datetime(year, month, 1)
            days_from_start = (month_start - calendar_start).days
            week_position = days_from_start // 7
            month_positions.append((week_position, calendar.month_abbr[month]))
        
        for pos, month_name in month_positions:
            if pos < weeks:
                ax.text(pos, 7.8, month_name, fontsize=12, color='#7d8590', 
                       ha='left', weight='bold')
        
        # Enhanced day labels
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for i, day in enumerate(days):
            ax.text(-2, 6-i, day, fontsize=11, color='#7d8590', 
                   ha='right', va='center', weight='bold')
        
        ax.set_xlim(-3, weeks)
        ax.set_ylim(-0.5, 8.5)
        ax.set_aspect('equal')
        ax.axis('off')
        
        # Enhanced legend
        legend_x = weeks - 20
        legend_y = -0.5
        ax.text(legend_x, legend_y, 'Less', fontsize=12, color='#7d8590', 
               ha='left', va='center', weight='bold')
        
        for i, (intensity, color) in enumerate(self.colors.items()):
            rect = patches.Rectangle((legend_x + 3 + i * 1.5, legend_y - 0.3), 1.2, 0.6,
                                   linewidth=1, edgecolor='#21262d', facecolor=color)
            ax.add_patch(rect)
            
            # Add intensity labels
            if intensity in [0, 2, 4, 5]:
                labels = {0: '0', 2: '3-7', 4: '8-15', 5: '15+'}
                ax.text(legend_x + 3.6 + i * 1.5, legend_y + 0.5, labels[intensity],
                       fontsize=8, color='#7d8590', ha='center')
        
        ax.text(legend_x + 12, legend_y, 'More', fontsize=12, color='#7d8590', 
               ha='left', va='center', weight='bold')
    
    def _draw_weekly_summary(self, ax, daily_progress: dict, year: int):
        """Draw weekly summary bar chart"""
        ax.set_facecolor('#0d1117')
        
        # Calculate weekly totals
        weekly_data = defaultdict(int)
        for date_str, progress in daily_progress.items():
            if date_str.startswith(str(year)):
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                week_num = date_obj.isocalendar()[1]
                weekly_data[week_num] += progress.get('problems_solved', 0)
        
        weeks = list(range(1, 54))  # 53 weeks in a year
        problems = [weekly_data.get(week, 0) for week in weeks]
        
        bars = ax.bar(weeks, problems, color='#26a641', alpha=0.7, edgecolor='#39d353')
        
        # Highlight exceptional weeks
        max_week_problems = max(problems) if problems else 0
        for i, bar in enumerate(bars):
            if problems[i] >= max_week_problems * 0.8 and problems[i] > 0:
                bar.set_color('#39d353')
                bar.set_edgecolor('#00ff00')
                bar.set_linewidth(2)
        
        ax.set_title('Weekly Problem Count', fontsize=14, color='#f0f6fc', weight='bold')
        ax.set_xlabel('Week Number', color='#7d8590')
        ax.set_ylabel('Problems Solved', color='#7d8590')
        ax.tick_params(colors='#7d8590')
        ax.grid(True, alpha=0.2, color='#7d8590')
        
        # Add average line
        if problems:
            avg_problems = sum(problems) / len(problems)
            ax.axhline(y=avg_problems, color='#ffa500', linestyle='--', 
                      label=f'Average: {avg_problems:.1f}')
            ax.legend(facecolor='#0d1117', edgecolor='#7d8590', labelcolor='#7d8590')
    
    def _draw_daily_statistics(self, ax, daily_progress: dict, year: int):
        """Draw daily statistics pie chart"""
        ax.set_facecolor('#0d1117')
        
        # Calculate daily activity distribution
        activity_levels = {'Inactive': 0, 'Light (1-2)': 0, 'Moderate (3-5)': 0, 
                          'Heavy (6-10)': 0, 'Extreme (10+)': 0}
        
        for date_str, progress in daily_progress.items():
            if date_str.startswith(str(year)):
                problems = progress.get('problems_solved', 0)
                if problems == 0:
                    activity_levels['Inactive'] += 1
                elif problems <= 2:
                    activity_levels['Light (1-2)'] += 1
                elif problems <= 5:
                    activity_levels['Moderate (3-5)'] += 1
                elif problems <= 10:
                    activity_levels['Heavy (6-10)'] += 1
                else:
                    activity_levels['Extreme (10+)'] += 1
        
        # Create pie chart
        labels = list(activity_levels.keys())
        sizes = list(activity_levels.values())
        colors = ['#0d1117', '#0e4429', '#006d32', '#26a641', '#39d353']
        
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, 
                                         autopct='%1.1f%%', startangle=90,
                                         textprops={'color': '#f0f6fc', 'fontsize': 10})
        
        ax.set_title('Daily Activity Distribution', fontsize=12, color='#f0f6fc', weight='bold')
    
    def _draw_difficulty_distribution(self, ax, daily_progress: dict, year: int):
        """Draw difficulty distribution stacked bar"""
        ax.set_facecolor('#0d1117')
        
        # Calculate monthly difficulty distribution
        monthly_data = defaultdict(lambda: {'easy': 0, 'medium': 0, 'hard': 0})
        
        for date_str, progress in daily_progress.items():
            if date_str.startswith(str(year)):
                month = int(date_str.split('-')[1])
                monthly_data[month]['easy'] += progress.get('easy_solved', 0)
                monthly_data[month]['medium'] += progress.get('medium_solved', 0)
                monthly_data[month]['hard'] += progress.get('hard_solved', 0)
        
        months = list(range(1, 13))
        easy_counts = [monthly_data[month]['easy'] for month in months]
        medium_counts = [monthly_data[month]['medium'] for month in months]
        hard_counts = [monthly_data[month]['hard'] for month in months]
        
        width = 0.8
        ax.bar(months, easy_counts, width, label='Easy', color='#00ff00', alpha=0.7)
        ax.bar(months, medium_counts, width, bottom=easy_counts, 
               label='Medium', color='#ffa500', alpha=0.7)
        
        bottom_hard = [easy_counts[i] + medium_counts[i] for i in range(len(months))]
        ax.bar(months, hard_counts, width, bottom=bottom_hard, 
               label='Hard', color='#ff0000', alpha=0.7)
        
        ax.set_title('Monthly Difficulty Distribution', fontsize=12, color='#f0f6fc', weight='bold')
        ax.set_xlabel('Month', color='#7d8590')
        ax.set_ylabel('Problems', color='#7d8590')
        ax.tick_params(colors='#7d8590')
        ax.legend(facecolor='#0d1117', edgecolor='#7d8590', labelcolor='#7d8590')
        ax.grid(True, alpha=0.2, color='#7d8590')
    
    def _draw_progress_trend(self, ax, daily_progress: dict, year: int):
        """Draw cumulative progress trend"""
        ax.set_facecolor('#0d1117')
        
        # Calculate cumulative progress
        dates = []
        cumulative_problems = []
        cumulative_count = 0
        
        # Sort dates
        sorted_dates = sorted([d for d in daily_progress.keys() if d.startswith(str(year))])
        
        for date_str in sorted_dates:
            dates.append(datetime.strptime(date_str, '%Y-%m-%d'))
            cumulative_count += daily_progress[date_str].get('problems_solved', 0)
            cumulative_problems.append(cumulative_count)
        
        if dates:
            ax.plot(dates, cumulative_problems, color='#39d353', linewidth=3, 
                   marker='o', markersize=2, alpha=0.8)
            
            # Add trend line
            if len(dates) > 1:
                x_numeric = [(d - dates[0]).days for d in dates]
                z = np.polyfit(x_numeric, cumulative_problems, 1)
                p = np.poly1d(z)
                ax.plot(dates, p(x_numeric), "--", color='#ffa500', alpha=0.8, 
                       label=f'Trend: +{z[0]:.1f}/day')
        
        ax.set_title('Cumulative Progress', fontsize=12, color='#f0f6fc', weight='bold')
        ax.set_xlabel('Date', color='#7d8590')
        ax.set_ylabel('Total Problems', color='#7d8590')
        ax.tick_params(colors='#7d8590')
        ax.grid(True, alpha=0.2, color='#7d8590')
        
        if dates:
            ax.legend(facecolor='#0d1117', edgecolor='#7d8590', labelcolor='#7d8590')
    
    def _draw_weekly_consistency(self, ax, daily_progress: dict, year: int):
        """Draw weekly consistency heatmap"""
        ax.set_facecolor('#0d1117')
        
        # Create weekly consistency matrix (7 days x 52 weeks)
        consistency_matrix = np.zeros((7, 52))
        
        for date_str, progress in daily_progress.items():
            if date_str.startswith(str(year)):
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                week_num = min(date_obj.isocalendar()[1] - 1, 51)  # 0-indexed, max 51
                day_of_week = date_obj.weekday()  # 0 = Monday
                
                problems = progress.get('problems_solved', 0)
                consistency_matrix[day_of_week, week_num] = min(problems, 10)  # Cap at 10 for visualization
        
        # Create heatmap
        im = ax.imshow(consistency_matrix, cmap='Greens', aspect='auto', alpha=0.8)
        
        # Add day labels
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        ax.set_yticks(range(7))
        ax.set_yticklabels(days, color='#7d8590')
        
        # Add week labels (every 4 weeks)
        week_labels = range(0, 52, 4)
        ax.set_xticks(week_labels)
        ax.set_xticklabels([f'W{w+1}' for w in week_labels], color='#7d8590')
        
        ax.set_title('Weekly Consistency Pattern (Problems per Day)', 
                    fontsize=12, color='#f0f6fc', weight='bold')
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax, shrink=0.8)
        cbar.set_label('Problems', color='#7d8590')
        cbar.ax.tick_params(colors='#7d8590')
    
    def _calculate_max_streak(self, submission_calendar: dict, year: int) -> int:
        """Calculate maximum consecutive days with submissions"""
        max_streak = 0
        current_streak = 0
        
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31)
        current_date = start_date
        
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            if submission_calendar.get(date_str, 0) > 0:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 0
            current_date += timedelta(days=1)
        
        return max_streak
    
    def _calculate_current_streak(self, submission_calendar: dict, year: int) -> int:
        """Calculate current consecutive days with submissions"""
        current_streak = 0
        today = datetime.now()
        current_date = today
        
        while current_date.year >= year:
            date_str = current_date.strftime('%Y-%m-%d')
            if submission_calendar.get(date_str, 0) > 0:
                current_streak += 1
            else:
                break
            current_date -= timedelta(days=1)
        
        return current_streak
    
    def generate_class_comparison_heatmap(self, class_data: List[dict], year: int = None) -> io.BytesIO:
        """Generate class-wide comparison heatmap"""
        if year is None:
            year = datetime.now().year
        
        fig, axes = plt.subplots(len(class_data), 1, figsize=(20, 3 * len(class_data)))
        if len(class_data) == 1:
            axes = [axes]
        
        fig.patch.set_facecolor('#0d1117')
        
        for idx, user_data in enumerate(class_data):
            ax = axes[idx]
            ax.set_facecolor('#0d1117')
            
            username = user_data.get('username', f'User {idx+1}')
            submission_calendar = user_data.get('submission_calendar', {})
            
            # Draw individual heatmap
            self._draw_yearly_heatmap(ax, submission_calendar, username, year)
        
        plt.tight_layout()
        
        # Save to BytesIO
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight',
                   facecolor='#0d1117', edgecolor='none')
        buffer.seek(0)
        plt.close()
        
        return buffer

# Global instance
enhanced_heatmap_generator = EnhancedHeatmapGenerator()
