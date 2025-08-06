# LeetCode Analytics Frontend - Complete Setup Guide

## Prerequisites

- Node.js 18+ installed
- Git installed
- VS Code (recommended)

## Setup Instructions

### 1. Create a new Next.js project in a separate folder:

```bash
# Navigate to your desired location (NOT in the Discord bot folder)
cd "C:\Users\sudhu\OneDrive\Desktop\Department Projects"

# Create new Next.js project
npx create-next-app@latest leetcode-analytics --typescript --tailwind --eslint --app --src-dir --import-alias "@/*"

# Navigate into the project
cd leetcode-analytics
```

### 2. Install additional dependencies:

```bash
npm install lucide-react recharts date-fns
npm install -D @types/node
```

### 3. Copy the generated files:

Copy these files from the Discord bot folder to your Next.js project:

- `types_leetcode.ts` → `src/types/leetcode.ts`
- `Dashboard.tsx` → `src/components/Dashboard.tsx`
- `UserCard.tsx` → `src/components/UserCard.tsx`

### 4. Create the main page:

Create `src/app/page.tsx`:

```tsx
import Dashboard from "@/components/Dashboard";

export default function Home() {
  return <Dashboard />;
}
```

### 5. Update `src/app/layout.tsx`:

```tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "LeetCode Analytics Dashboard",
  description: "Analytics dashboard for LeetCode user statistics",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body
        className={`${inter.className} bg-gradient-to-br from-gray-900 via-black to-purple-900 min-h-screen`}
      >
        {children}
      </body>
    </html>
  );
}
```

### 6. Copy the collected data:

Once data collection is complete, copy:

- `users_analytics.json` from Discord bot folder to `public/users_analytics.json` in Next.js project

### 7. Run the development server:

```bash
npm run dev
```

Visit `http://localhost:3000` to see your dashboard!

## File Structure

```
leetcode-analytics/
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── globals.css
│   ├── components/
│   │   ├── Dashboard.tsx
│   │   └── UserCard.tsx
│   └── types/
│       └── leetcode.ts
├── public/
│   └── users_analytics.json
└── package.json
```

## Features

✅ **Interactive Dashboard**: Search, filter, and sort users
✅ **Responsive Design**: Works on desktop and mobile
✅ **Dark Theme**: Beautiful purple/blue gradient theme
✅ **User Cards**: Detailed stats with progress bars
✅ **Skill Levels**: Automatic categorization (Beginner → Expert)
✅ **Real-time Stats**: Dynamic calculations and visualizations
✅ **Direct Links**: Links to actual LeetCode profiles

## Data Collection Status

The data collector is currently running and gathering:

- `.da` (Difficulty Analysis)
- `.fp` (Full Profile)
- `.heatmap` (Activity Heatmap)
- `.consistency_stats` (Streak and Activity)

Progress will be saved to `users_analytics.json` when complete.

## Troubleshooting

If you encounter issues:

1. Ensure Node.js 18+ is installed
2. Delete `node_modules` and `package-lock.json`, then run `npm install`
3. Check that all files are copied to correct locations
4. Verify `users_analytics.json` is in the `public` folder

## Future Enhancements

- Individual user detail pages
- Charts and graphs for trends
- Comparison features
- Export functionality
- Real-time updates

---

**Note**: Keep the Discord bot folder separate from the Next.js project to avoid conflicts!
