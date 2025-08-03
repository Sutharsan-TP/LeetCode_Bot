# LeetCode Analytics Frontend - Automated Setup Script
# Run this in PowerShell as Administrator if needed

Write-Host "🚀 LeetCode Analytics Frontend Setup" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan

# Check if Node.js is installed
Write-Host "Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✅ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js not found. Please install Node.js 18+ first." -ForegroundColor Red
    Write-Host "Download from: https://nodejs.org/" -ForegroundColor Yellow
    exit 1
}

# Navigate to parent directory
$parentDir = "C:\Users\sudhu\OneDrive\Desktop\Department Projects"
Set-Location $parentDir

Write-Host "📂 Current directory: $parentDir" -ForegroundColor Yellow

# Create Next.js project
Write-Host "Creating Next.js project..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Gray

try {
    npx create-next-app@latest leetcode-analytics --typescript --tailwind --eslint --app --src-dir --import-alias "@/*" --yes
    Write-Host "✅ Next.js project created successfully!" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to create Next.js project" -ForegroundColor Red
    exit 1
}

# Navigate to project directory
Set-Location "leetcode-analytics"
Write-Host "📂 Entered project directory" -ForegroundColor Yellow

# Install additional dependencies
Write-Host "Installing additional packages..." -ForegroundColor Yellow
try {
    npm install lucide-react recharts date-fns
    npm install -D @types/node
    Write-Host "✅ Dependencies installed successfully!" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Create directory structure
Write-Host "Creating directory structure..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "src\components" | Out-Null
New-Item -ItemType Directory -Force -Path "src\types" | Out-Null
Write-Host "✅ Directories created!" -ForegroundColor Green

# Copy files from Discord bot folder
$discordBotPath = "..\lc_discord_bot"
Write-Host "Copying files from Discord bot folder..." -ForegroundColor Yellow

try {
    # Copy TypeScript types
    if (Test-Path "$discordBotPath\types_leetcode.ts") {
        Copy-Item "$discordBotPath\types_leetcode.ts" "src\types\leetcode.ts"
        Write-Host "✅ Copied leetcode types" -ForegroundColor Green
    }

    # Copy Dashboard component
    if (Test-Path "$discordBotPath\Dashboard.tsx") {
        Copy-Item "$discordBotPath\Dashboard.tsx" "src\components\Dashboard.tsx"
        Write-Host "✅ Copied Dashboard component" -ForegroundColor Green
    }

    # Copy UserCard component
    if (Test-Path "$discordBotPath\UserCard.tsx") {
        Copy-Item "$discordBotPath\UserCard.tsx" "src\components\UserCard.tsx"
        Write-Host "✅ Copied UserCard component" -ForegroundColor Green
    }

    Write-Host "✅ All components copied successfully!" -ForegroundColor Green
} catch {
    Write-Host "❌ Error copying files from Discord bot folder" -ForegroundColor Red
    Write-Host "You'll need to copy them manually:" -ForegroundColor Yellow
    Write-Host "- types_leetcode.ts → src\types\leetcode.ts" -ForegroundColor Yellow
    Write-Host "- Dashboard.tsx → src\components\Dashboard.tsx" -ForegroundColor Yellow
    Write-Host "- UserCard.tsx → src\components\UserCard.tsx" -ForegroundColor Yellow
}

# Create main page
Write-Host "Creating main page..." -ForegroundColor Yellow
$pageContent = @"
import Dashboard from '@/components/Dashboard';

export default function Home() {
  return <Dashboard />;
}
"@
$pageContent | Out-File -FilePath "src\app\page.tsx" -Encoding UTF8
Write-Host "✅ Main page created!" -ForegroundColor Green

# Update layout
Write-Host "Updating layout..." -ForegroundColor Yellow
$layoutContent = @"
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'LeetCode Analytics Dashboard',
  description: 'Analytics dashboard for LeetCode user statistics',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-gradient-to-br from-gray-900 via-black to-purple-900 min-h-screen`}>
        {children}
      </body>
    </html>
  );
}
"@
$layoutContent | Out-File -FilePath "src\app\layout.tsx" -Encoding UTF8
Write-Host "✅ Layout updated!" -ForegroundColor Green

# Check for analytics data
Write-Host "Checking for analytics data..." -ForegroundColor Yellow
if (Test-Path "$discordBotPath\users_analytics.json") {
    Copy-Item "$discordBotPath\users_analytics.json" "public\users_analytics.json"
    Write-Host "✅ Analytics data found and copied!" -ForegroundColor Green
} else {
    Write-Host "⚠️  Analytics data not found. Data collection may still be running." -ForegroundColor Yellow
    Write-Host "   Copy users_analytics.json to public\ folder when ready." -ForegroundColor Yellow
}

Write-Host "" -ForegroundColor White
Write-Host "🎉 Setup Complete!" -ForegroundColor Green
Write-Host "=================" -ForegroundColor Green
Write-Host "" -ForegroundColor White
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Wait for data collection to complete" -ForegroundColor White
Write-Host "2. Copy users_analytics.json to public\ folder" -ForegroundColor White
Write-Host "3. Run: npm run dev" -ForegroundColor White
Write-Host "4. Open: http://localhost:3000" -ForegroundColor White
Write-Host "" -ForegroundColor White
Write-Host "Project location: $PWD" -ForegroundColor Yellow
Write-Host "" -ForegroundColor White

# Ask if user wants to start dev server
$response = Read-Host "Would you like to start the development server now? (y/n)"
if ($response -eq "y" -or $response -eq "Y" -or $response -eq "yes") {
    Write-Host "Starting development server..." -ForegroundColor Yellow
    Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
    npm run dev
}
