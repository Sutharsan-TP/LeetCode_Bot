# LeetCode Analytics Dashboard

A Next.js frontend for displaying comprehensive LeetCode analytics for multiple users.

## Features

- 📊 **Difficulty Analysis** - Skill progression and problem distribution
- 🔥 **Heatmap Visualization** - GitHub-style submission calendar
- 📈 **Consistency Stats** - Streaks and activity patterns
- 👤 **Full Profiles** - Comprehensive user analytics
- 🏆 **Leaderboards** - Rankings by various metrics
- 📱 **Responsive Design** - Works on all devices

## Data Sources

This dashboard displays data collected from LeetCode for users listed in `users.json`:

- Difficulty Analysis (`.da` command data)
- Consistency Statistics (streak calculations)
- Submission Heatmaps (calendar visualization)
- Full Profiles (comprehensive analytics)

## Setup Instructions

1. **Create new folder for Next.js project:**

   ```bash
   mkdir leetcode-dashboard
   cd leetcode-dashboard
   ```

2. **Initialize Next.js project:**

   ```bash
   npx create-next-app@latest . --typescript --tailwind --eslint --app
   ```

3. **Install additional dependencies:**

   ```bash
   npm install recharts @heroicons/react clsx date-fns
   npm install -D @types/node
   ```

4. **Copy data files:**

   - Copy `frontend_data/` folder from Discord bot project
   - Place in `public/data/` directory

5. **Run development server:**
   ```bash
   npm run dev
   ```

## File Structure

```
leetcode-dashboard/
├── app/
│   ├── components/
│   │   ├── UserCard.tsx
│   │   ├── DifficultyChart.tsx
│   │   ├── HeatmapVisualization.tsx
│   │   ├── ConsistencyStats.tsx
│   │   └── Leaderboard.tsx
│   ├── users/
│   │   └── [id]/
│   │       └── page.tsx
│   ├── layout.tsx
│   └── page.tsx
├── public/
│   └── data/
│       ├── all_users_data.json
│       ├── summary.json
│       └── individual user files...
└── types/
    └── leetcode.ts
```

## Key Components

- **Dashboard Page** - Overview of all users with filters
- **User Detail Page** - Comprehensive analytics for individual users
- **Heatmap Component** - Interactive submission calendar
- **Charts** - Various data visualizations using Recharts
- **Search & Filter** - Find users by skill level, activity, etc.

## Technologies Used

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization
- **Heroicons** - Icons
- **Date-fns** - Date utilities

## Data Collection

Data is collected from your Discord bot using `data_collector.py` which:

1. Fetches data for all users in `users.json`
2. Generates individual JSON files for each user
3. Creates combined data file for the frontend
4. Calculates summary statistics

Run the collector periodically to update the dashboard with fresh data.
