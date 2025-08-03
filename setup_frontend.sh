#!/bin/bash

# LeetCode Analytics Dashboard Setup Script
# Run this script to create and set up the Next.js frontend

echo "🚀 Setting up LeetCode Analytics Dashboard..."

# Create project directory
mkdir -p leetcode-dashboard
cd leetcode-dashboard

# Initialize Next.js project with TypeScript and Tailwind CSS
echo "📦 Creating Next.js project..."
npx create-next-app@latest . --typescript --tailwind --eslint --app --src-dir --import-alias="@/*"

# Install additional dependencies
echo "📦 Installing additional packages..."
npm install recharts @heroicons/react clsx date-fns lucide-react

# Install dev dependencies
npm install -D @types/node

# Create directory structure
echo "📁 Creating directory structure..."
mkdir -p src/components
mkdir -p src/types
mkdir -p src/lib
mkdir -p public/data

# Copy data files from Discord bot project
echo "📊 Copying data files..."
cp ../lc_discord_bot/frontend_data/* public/data/

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. cd leetcode-dashboard"
echo "2. Copy the component files I'll create"
echo "3. npm run dev"
echo ""
echo "🌐 Dashboard will be available at http://localhost:3000"
