# LeetCode Analytics with Supabase - Automated Setup Script
# Run this script after setting up your Supabase project

param(
    [string]$SupabaseUrl = "",
    [string]$SupabaseKey = "",
    [string]$ProjectPath = "leetcode-analytics-dashboard"
)

Write-Host "🚀 LeetCode Analytics with Supabase - Automated Setup" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan

# Check if parameters are provided
if (-not $SupabaseUrl -or -not $SupabaseKey) {
    Write-Host "❌ Missing Supabase credentials!" -ForegroundColor Red
    Write-Host "Usage: .\setup_supabase.ps1 -SupabaseUrl 'YOUR_URL' -SupabaseKey 'YOUR_KEY'" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Get these from your Supabase dashboard:" -ForegroundColor Yellow
    Write-Host "  1. Go to Settings > API" -ForegroundColor Gray
    Write-Host "  2. Copy Project URL and anon public key" -ForegroundColor Gray
    exit 1
}

# Check Node.js
Write-Host "Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✅ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js not found. Please install Node.js 18+ first." -ForegroundColor Red
    exit 1
}

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python first." -ForegroundColor Red
    exit 1
}

# Navigate to parent directory
$parentDir = "C:\Users\sudhu\OneDrive\Desktop\Department Projects"
Set-Location $parentDir
Write-Host "📂 Working directory: $parentDir" -ForegroundColor Yellow

# Step 1: Install Python dependencies for migration
Write-Host "`n🐍 Step 1: Installing Python dependencies..." -ForegroundColor Cyan
try {
    pip install supabase asyncio-throttle
    Write-Host "✅ Python dependencies installed!" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install Python dependencies" -ForegroundColor Red
    exit 1
}

# Step 2: Run data migration
Write-Host "`n📊 Step 2: Running data migration to Supabase..." -ForegroundColor Cyan
Set-Location "lc_discord_bot"

# Update migration script with credentials
$migrationScript = Get-Content "supabase_migrator.py" -Raw
$migrationScript = $migrationScript -replace 'SUPABASE_URL = "YOUR_SUPABASE_URL"', "SUPABASE_URL = `"$SupabaseUrl`""
$migrationScript = $migrationScript -replace 'SUPABASE_KEY = "YOUR_SUPABASE_ANON_KEY"', "SUPABASE_KEY = `"$SupabaseKey`""
$migrationScript | Out-File "supabase_migrator_configured.py" -Encoding UTF8

try {
    python supabase_migrator_configured.py
    Write-Host "✅ Data migration completed!" -ForegroundColor Green
} catch {
    Write-Host "❌ Data migration failed. Check your Supabase credentials and database schema." -ForegroundColor Red
    Write-Host "   Make sure you've run the SQL schema in Supabase first!" -ForegroundColor Yellow
    exit 1
}

# Clean up temporary file
Remove-Item "supabase_migrator_configured.py" -ErrorAction SilentlyContinue

# Step 3: Create Next.js project
Write-Host "`n🌐 Step 3: Creating Next.js project..." -ForegroundColor Cyan
Set-Location $parentDir

if (Test-Path $ProjectPath) {
    Write-Host "⚠️  Project directory already exists. Removing..." -ForegroundColor Yellow
    Remove-Item $ProjectPath -Recurse -Force
}

try {
    npx create-next-app@latest $ProjectPath --typescript --tailwind --eslint --app --src-dir --import-alias "@/*" --yes
    Write-Host "✅ Next.js project created!" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to create Next.js project" -ForegroundColor Red
    exit 1
}

# Step 4: Install additional dependencies
Write-Host "`n📦 Step 4: Installing additional dependencies..." -ForegroundColor Cyan
Set-Location $ProjectPath

try {
    npm install @supabase/supabase-js @tanstack/react-query framer-motion lucide-react recharts date-fns clsx tailwind-merge vaul
    npm install -D @tailwindcss/typography
    Write-Host "✅ Dependencies installed!" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Step 5: Create environment file
Write-Host "`n🔧 Step 5: Creating environment configuration..." -ForegroundColor Cyan
$envContent = @"
NEXT_PUBLIC_SUPABASE_URL=$SupabaseUrl
NEXT_PUBLIC_SUPABASE_ANON_KEY=$SupabaseKey
"@
$envContent | Out-File ".env.local" -Encoding UTF8
Write-Host "✅ Environment file created!" -ForegroundColor Green

# Step 6: Copy component files
Write-Host "`n📋 Step 6: Setting up project structure..." -ForegroundColor Cyan

# Create directories
New-Item -ItemType Directory -Force -Path "src\components" | Out-Null
New-Item -ItemType Directory -Force -Path "src\lib" | Out-Null

# Copy and modify files from Discord bot folder
$discordBotPath = "..\lc_discord_bot"

try {
    # Copy Supabase client
    if (Test-Path "$discordBotPath\supabase_client.ts") {
        Copy-Item "$discordBotPath\supabase_client.ts" "src\lib\supabase.ts"
        Write-Host "✅ Copied Supabase client" -ForegroundColor Green
    }

    # Copy components
    $components = @(
        @{src="ModernUserCard.tsx"; dest="src\components\UserCard.tsx"},
        @{src="StatsCard.tsx"; dest="src\components\StatsCard.tsx"},
        @{src="SkillDistributionChart.tsx"; dest="src\components\SkillDistributionChart.tsx"},
        @{src="TopLanguagesChart.tsx"; dest="src\components\TopLanguagesChart.tsx"}
    )

    foreach ($component in $components) {
        if (Test-Path "$discordBotPath\$($component.src)") {
            Copy-Item "$discordBotPath\$($component.src)" $component.dest
            Write-Host "✅ Copied $($component.src)" -ForegroundColor Green
        }
    }

    Write-Host "✅ All components copied successfully!" -ForegroundColor Green
} catch {
    Write-Host "❌ Error copying files. You may need to copy them manually." -ForegroundColor Red
}

# Step 7: Create main application files
Write-Host "`n🏗️  Step 7: Creating application files..." -ForegroundColor Cyan

# Create providers
$providersContent = @'
'use client'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useState } from 'react'

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () => new QueryClient({
      defaultOptions: {
        queries: {
          staleTime: 60 * 1000,
          refetchOnWindowFocus: false,
        },
      },
    })
  )

  return (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  )
}
'@
$providersContent | Out-File "src\app\providers.tsx" -Encoding UTF8

# Update layout
$layoutContent = @'
import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { Providers } from './providers'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'LeetCode Analytics Dashboard',
  description: 'Comprehensive analytics dashboard for LeetCode user statistics',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <Providers>
          {children}
        </Providers>
      </body>
    </html>
  )
}
'@
$layoutContent | Out-File "src\app\layout.tsx" -Encoding UTF8

# Create main dashboard page (simplified version)
$pageContent = @'
'use client'

import { useState, useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, LayoutGrid, List, Users, TrendingUp, Trophy, Activity } from 'lucide-react'
import { getUserOverview } from '@/lib/supabase'

export default function Dashboard() {
  const [searchTerm, setSearchTerm] = useState('')
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid')

  const { data: users = [], isLoading } = useQuery({
    queryKey: ['users'],
    queryFn: getUserOverview
  })

  const filteredUsers = useMemo(() => {
    return users.filter(user => 
      user.display_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.leetcode_id.toLowerCase().includes(searchTerm.toLowerCase())
    )
  }, [users, searchTerm])

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
        <div className="text-white text-xl">Loading analytics...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center mb-12">
          <h1 className="text-4xl md:text-6xl font-bold text-white mb-4">
            LeetCode Analytics
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400">
              {" "}Dashboard
            </span>
          </h1>
          <p className="text-xl text-gray-300">
            Comprehensive analytics for {users.length} users
          </p>
        </div>

        <div className="bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6 mb-8">
          <div className="flex flex-col lg:flex-row gap-4 items-center justify-between">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search users..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-400 focus:border-purple-500"
              />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {filteredUsers.map((user) => (
            <div key={user.id} className="bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6 hover:border-purple-500/30 transition-all">
              <div className="flex items-center space-x-3 mb-4">
                {user.avatar_url && (
                  <img
                    src={user.avatar_url}
                    alt={user.display_name}
                    className="w-12 h-12 rounded-full border-2 border-white/10"
                  />
                )}
                <div>
                  <h3 className="text-lg font-semibold text-white">{user.display_name}</h3>
                  <p className="text-gray-400 text-sm">@{user.leetcode_id}</p>
                </div>
              </div>
              
              <div className="grid grid-cols-3 gap-4 mb-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-400">{user.total_solved}</div>
                  <div className="text-xs text-gray-400">Solved</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-400">{user.overall_acceptance_rate.toFixed(1)}%</div>
                  <div className="text-xs text-gray-400">Rate</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-purple-400">{user.current_streak}</div>
                  <div className="text-xs text-gray-400">Streak</div>
                </div>
              </div>

              <div className="text-center">
                <span className="px-3 py-1 rounded-full text-xs font-medium text-white bg-gradient-to-r from-purple-500 to-blue-500">
                  {user.skill_level}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
'@
$pageContent | Out-File "src\app\page.tsx" -Encoding UTF8

Write-Host "✅ Application files created!" -ForegroundColor Green

# Step 8: Final setup
Write-Host "`n🎯 Final Setup..." -ForegroundColor Cyan

# Update package.json scripts
$packageJson = Get-Content "package.json" | ConvertFrom-Json
$packageJson.scripts.dev = "next dev"
$packageJson.scripts.build = "next build"
$packageJson.scripts.start = "next start"
$packageJson | ConvertTo-Json -Depth 10 | Out-File "package.json" -Encoding UTF8

Write-Host "✅ Package.json updated!" -ForegroundColor Green

Write-Host "`n🎉 Setup Complete!" -ForegroundColor Green
Write-Host "==================" -ForegroundColor Green
Write-Host ""
Write-Host "Your LeetCode Analytics Dashboard is ready!" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Run: npm run dev" -ForegroundColor White
Write-Host "2. Open: http://localhost:3000" -ForegroundColor White
Write-Host "3. Enjoy your analytics dashboard!" -ForegroundColor White
Write-Host ""
Write-Host "Project location: $PWD" -ForegroundColor Gray
Write-Host ""

# Ask if user wants to start dev server
$response = Read-Host "Would you like to start the development server now? (y/n)"
if ($response -eq "y" -or $response -eq "Y" -or $response -eq "yes") {
    Write-Host "Starting development server..." -ForegroundColor Yellow
    Write-Host "Opening http://localhost:3000 in your browser..." -ForegroundColor Gray
    Start-Process "http://localhost:3000"
    npm run dev
}
