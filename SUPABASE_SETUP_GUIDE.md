# 🚀 LeetCode Analytics with Supabase - Complete Setup Guide

## 📋 Overview

This guide will help you set up a modern LeetCode analytics dashboard with:

- **Supabase** backend with PostgreSQL database
- **Next.js 14** frontend with TypeScript
- **Framer Motion** animations
- **Recharts** for data visualization
- **Tailwind CSS** for styling

## 🛠️ Prerequisites

- Node.js 18+ installed
- Git installed
- Supabase account (free tier available)
- VS Code (recommended)

---

## 📊 Step 1: Supabase Setup

### 1.1 Create Supabase Project

1. Go to [supabase.com](https://supabase.com) and sign up/login
2. Click "New Project"
3. Choose your organization
4. Set project name: `leetcode-analytics`
5. Set database password (save this!)
6. Choose a region closest to you
7. Click "Create new project"

### 1.2 Set up Database Schema

1. Go to your Supabase dashboard
2. Navigate to **SQL Editor** in the left sidebar
3. Copy the entire content from `supabase_schema.sql`
4. Paste it in the SQL Editor and click **Run**
5. This will create all tables, indexes, and functions

### 1.3 Get API Keys

1. Go to **Settings** > **API** in your Supabase dashboard
2. Copy the **Project URL** and **anon public key**
3. Save these for later use

---

## 📦 Step 2: Install Dependencies

```bash
# Install Supabase Python client for data migration
pip install supabase

# You'll also need these for the data migration:
pip install asyncio-throttle
```

---

## 🔄 Step 3: Data Migration

### 3.1 Configure Migration Script

1. Open `supabase_migrator.py`
2. Replace these placeholders:
   ```python
   SUPABASE_URL = "YOUR_SUPABASE_URL"  # From Step 1.3
   SUPABASE_KEY = "YOUR_SUPABASE_ANON_KEY"  # From Step 1.3
   ```

### 3.2 Run Data Migration

```bash
python supabase_migrator.py
```

This will:

- ✅ Import all 61 users
- ✅ Upload user statistics
- ✅ Import skill analysis
- ✅ Upload programming language data
- ✅ Import activity heatmaps
- ✅ Upload consistency statistics
- ✅ Import user badges

---

## 🌐 Step 4: Next.js Frontend Setup

### 4.1 Create Next.js Project

```bash
# Navigate to your desired location
cd "C:\Users\sudhu\OneDrive\Desktop\Department Projects"

# Create new Next.js project
npx create-next-app@latest leetcode-analytics-dashboard --typescript --tailwind --eslint --app --src-dir --import-alias "@/*"

# Navigate into the project
cd leetcode-analytics-dashboard
```

### 4.2 Install Dependencies

```bash
# Install required packages
npm install @supabase/supabase-js @tanstack/react-query framer-motion lucide-react recharts date-fns clsx tailwind-merge vaul

# Install dev dependencies
npm install -D @tailwindcss/typography
```

### 4.3 Environment Configuration

Create `.env.local` in your project root:

```env
NEXT_PUBLIC_SUPABASE_URL=YOUR_SUPABASE_URL
NEXT_PUBLIC_SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_KEY
```

### 4.4 Copy Generated Files

Copy these files from the Discord bot folder to your Next.js project:

1. **`supabase_client.ts`** → `src/lib/supabase.ts`
2. **`modern_dashboard.tsx`** → `src/app/page.tsx`
3. **`ModernUserCard.tsx`** → `src/components/UserCard.tsx`
4. **`StatsCard.tsx`** → `src/components/StatsCard.tsx`
5. **`SkillDistributionChart.tsx`** → `src/components/SkillDistributionChart.tsx`
6. **`TopLanguagesChart.tsx`** → `src/components/TopLanguagesChart.tsx`

### 4.5 Update App Layout

Replace `src/app/layout.tsx`:

```tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Providers } from "./providers";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "LeetCode Analytics Dashboard",
  description: "Comprehensive analytics dashboard for LeetCode user statistics",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
```

### 4.6 Create Providers

Create `src/app/providers.tsx`:

```tsx
"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000, // 1 minute
            refetchOnWindowFocus: false,
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
}
```

---

## 🎨 Step 5: Advanced Features

### 5.1 User Detail Pages

Create `src/app/users/[id]/page.tsx` for individual user details with:

- Detailed statistics
- Activity heatmap calendar
- Progress charts
- Badge collection
- Language breakdown

### 5.2 Leaderboards

Create `src/app/leaderboard/page.tsx` with:

- Top performers by problems solved
- Streak leaderboards
- Recent activity rankings
- Skill level comparisons

### 5.3 Analytics Dashboard

Create `src/app/analytics/page.tsx` with:

- Department-wide statistics
- Progress trends over time
- Comparative analysis
- Export functionality

---

## 🚀 Step 6: Run the Application

```bash
# Start development server
npm run dev

# Open in browser
# http://localhost:3000
```

---

## 📁 Final Project Structure

```
leetcode-analytics-dashboard/
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx (Dashboard)
│   │   ├── providers.tsx
│   │   ├── users/[id]/page.tsx
│   │   ├── leaderboard/page.tsx
│   │   └── analytics/page.tsx
│   ├── components/
│   │   ├── UserCard.tsx
│   │   ├── StatsCard.tsx
│   │   ├── SkillDistributionChart.tsx
│   │   ├── TopLanguagesChart.tsx
│   │   ├── ActivityHeatmap.tsx
│   │   └── Leaderboard.tsx
│   └── lib/
│       └── supabase.ts
├── .env.local
└── package.json
```

---

## 🌟 Features Included

✅ **Modern UI/UX**: Dark theme with purple gradients and glassmorphism
✅ **Responsive Design**: Works perfectly on desktop and mobile
✅ **Real-time Data**: Direct connection to Supabase for live updates
✅ **Advanced Filtering**: Search by name, school, skill level
✅ **Multiple Views**: Grid and list view modes
✅ **Animated Components**: Smooth transitions with Framer Motion
✅ **Data Visualization**: Charts for skill distribution and languages
✅ **Performance Optimized**: React Query for caching and optimization
✅ **TypeScript**: Full type safety throughout the application

---

## 🔧 Troubleshooting

### Common Issues:

1. **Environment Variables**: Ensure `.env.local` is in the project root
2. **Supabase Connection**: Check URL and key are correct
3. **Data Migration**: Ensure all tables are created before migration
4. **Dependencies**: Run `npm install` if modules are missing

### Performance Optimization:

1. **Database Indexes**: Already included in schema for optimal queries
2. **Image Optimization**: Next.js automatically optimizes images
3. **Caching**: React Query handles intelligent caching
4. **Code Splitting**: Next.js automatically splits code

---

## 🎯 Next Steps

1. **Custom Domains**: Set up custom domain in Vercel/Netlify
2. **Authentication**: Add user authentication for admin features
3. **Real-time Updates**: Implement WebSocket for live data
4. **Mobile App**: Consider React Native version
5. **API Integration**: Direct LeetCode API integration for real-time updates

---

## 📞 Support

If you encounter any issues:

1. Check the browser console for errors
2. Verify Supabase connection in Network tab
3. Ensure all environment variables are set
4. Check that the data migration completed successfully

**Happy coding!** 🚀
