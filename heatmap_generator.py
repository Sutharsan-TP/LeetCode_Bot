import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import calendar
import io
import pytz
from typing import Dict, List, Optional

class LeetCodeHeatmapGenerator:
    def __init__(self):
        self.colors = {
            0: '#0d1117',    # No activity - dark
            1: '#0e4429',    # Light green
            2: '#006d32',    # Medium green  
            3: '#26a641',    # Bright green
            4: '#39d353'     # Very bright green
        }
    
    def generate_submission_heatmap(self, submission_calendar: dict, username: str, year: int = None) -> io.BytesIO:
        """
        Generate a GitHub-style heatmap for LeetCode submissions
        submission_calendar: {date_string: submission_count, ...}
        """
        if year is None:
            year = datetime.now().year
        
        # Create figure
        fig, ax = plt.subplots(figsize=(15, 4))
        fig.patch.set_facecolor('#0d1117')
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
                    
                    # Map submission count to intensity level (0-4)
                    if submission_count == 0:
                        intensity = 0
                    elif submission_count <= 2:
                        intensity = 1
                    elif submission_count <= 5:
                        intensity = 2
                    elif submission_count <= 10:
                        intensity = 3
                    else:
                        intensity = 4
                    
                    heatmap_data[day, week] = intensity
                
                current_date += timedelta(days=1)
        
        # Draw the heatmap
        for week in range(weeks):
            for day in range(7):
                intensity = int(heatmap_data[day, week])
                color = self.colors[intensity]
                
                rect = patches.Rectangle((week, 6-day), 1, 1, 
                                       linewidth=1, edgecolor='#21262d', 
                                       facecolor=color)
                ax.add_patch(rect)
        
        # Add month labels
        month_positions = []
        current_date = datetime(year, 1, 1)
        for month in range(1, 13):
            month_start = datetime(year, month, 1)
            days_from_start = (month_start - calendar_start).days
            week_position = days_from_start // 7
            month_positions.append((week_position, calendar.month_abbr[month]))
        
        for pos, month_name in month_positions:
            if pos < weeks:
                ax.text(pos, 7.5, month_name, fontsize=10, color='#7d8590', ha='left')
        
        # Add day labels
        days = ['Mon', 'Wed', 'Fri']
        for i, day in enumerate([0, 2, 4]):
            ax.text(-1.5, 6-day, days[i], fontsize=10, color='#7d8590', ha='right', va='center')
        
        # Calculate statistics
        total_submissions = sum(submission_calendar.values())
        active_days = len([v for v in submission_calendar.values() if v > 0])
        max_streak = self._calculate_max_streak(submission_calendar, year)
        current_streak = self._calculate_current_streak(submission_calendar, year)
        
        # Set title and styling
        ax.set_title(f'{username}\'s LeetCode Activity in {year}\n'
                    f'{total_submissions} submissions • {active_days} active days • '
                    f'Max streak: {max_streak} days • Current streak: {current_streak} days',
                    fontsize=14, color='#f0f6fc', pad=20)
        
        ax.set_xlim(-2, weeks)
        ax.set_ylim(-0.5, 8)
        ax.set_aspect('equal')
        ax.axis('off')
        
        # Add legend
        legend_x = weeks - 15
        legend_y = -0.3
        ax.text(legend_x, legend_y, 'Less', fontsize=10, color='#7d8590', ha='left', va='center')
        
        for i, (intensity, color) in enumerate(self.colors.items()):
            rect = patches.Rectangle((legend_x + 2 + i * 1.2, legend_y - 0.2), 0.8, 0.4,
                                   linewidth=1, edgecolor='#21262d', facecolor=color)
            ax.add_patch(rect)
        
        ax.text(legend_x + 8, legend_y, 'More', fontsize=10, color='#7d8590', ha='left', va='center')
        
        plt.tight_layout()
        
        # Save to BytesIO
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight', 
                   facecolor='#0d1117', edgecolor='none')
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _calculate_max_streak(self, submission_calendar: dict, year: int) -> int:
        """Calculate the maximum consecutive days with submissions"""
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
        """Calculate current consecutive days with submissions (up to today)"""
        current_streak = 0
        today = datetime.now()
        current_date = today
        
        # Go backwards from today to find current streak
        while current_date.year >= year:
            date_str = current_date.strftime('%Y-%m-%d')
            if submission_calendar.get(date_str, 0) > 0:
                current_streak += 1
            else:
                break
            current_date -= timedelta(days=1)
        
        return current_streak
    
    def generate_monthly_comparison(self, users_data: List[dict], month: int, year: int) -> io.BytesIO:
        """Generate a comparison heatmap for multiple users for a specific month"""
        fig, axes = plt.subplots(len(users_data), 1, figsize=(12, 2 * len(users_data)))
        if len(users_data) == 1:
            axes = [axes]
        
        fig.patch.set_facecolor('#0d1117')
        
        # Get days in month
        days_in_month = calendar.monthrange(year, month)[1]
        
        for idx, user_data in enumerate(users_data):
            ax = axes[idx]
            ax.set_facecolor('#0d1117')
            
            username = user_data.get('username', 'Unknown')
            submission_calendar = user_data.get('submission_calendar', {})
            
            # Create daily grid for the month
            for day in range(1, days_in_month + 1):
                date_str = f"{year}-{month:02d}-{day:02d}"
                submission_count = submission_calendar.get(date_str, 0)
                
                # Map to intensity
                if submission_count == 0:
                    intensity = 0
                elif submission_count <= 2:
                    intensity = 1
                elif submission_count <= 5:
                    intensity = 2
                elif submission_count <= 10:
                    intensity = 3
                else:
                    intensity = 4
                
                color = self.colors[intensity]
                rect = patches.Rectangle((day-1, 0), 1, 1, 
                                       linewidth=1, edgecolor='#21262d', 
                                       facecolor=color)
                ax.add_patch(rect)
            
            # Add username and stats
            total_month_submissions = sum(submission_calendar.get(f"{year}-{month:02d}-{day:02d}", 0) 
                                        for day in range(1, days_in_month + 1))
            active_days = len([day for day in range(1, days_in_month + 1) 
                             if submission_calendar.get(f"{year}-{month:02d}-{day:02d}", 0) > 0])
            
            ax.set_title(f'{username} - {calendar.month_name[month]} {year} '
                        f'({total_month_submissions} submissions, {active_days} active days)',
                        fontsize=12, color='#f0f6fc', pad=10)
            
            ax.set_xlim(0, days_in_month)
            ax.set_ylim(0, 1)
            ax.set_aspect('equal')
            ax.axis('off')
        
        plt.tight_layout()
        
        # Save to BytesIO
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight',
                   facecolor='#0d1117', edgecolor='none')
        buffer.seek(0)
        plt.close()
        
        return buffer

# Global instance
heatmap_generator = LeetCodeHeatmapGenerator()
