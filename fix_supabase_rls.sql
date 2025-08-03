-- Fix RLS policies for user_profiles table to allow anonymous read access
-- Run this in Supabase SQL Editor

-- First, let's check current policies
SELECT schemaname, tablename, policyname, permissive, roles, cmd, qual 
FROM pg_policies 
WHERE tablename = 'user_profiles';

-- Drop existing policies if they exist
DROP POLICY IF EXISTS "Allow public read access" ON user_profiles;
DROP POLICY IF EXISTS "Allow authenticated insert" ON user_profiles;
DROP POLICY IF EXISTS "Allow authenticated update" ON user_profiles;

-- Create new, more permissive policies
-- Allow anonymous (public) read access
CREATE POLICY "Enable read access for all users" ON user_profiles
FOR SELECT USING (true);

-- Allow anonymous insert (for Discord bot)
CREATE POLICY "Enable insert for all users" ON user_profiles
FOR INSERT WITH CHECK (true);

-- Allow anonymous update (for Discord bot)
CREATE POLICY "Enable update for all users" ON user_profiles
FOR UPDATE USING (true) WITH CHECK (true);

-- Verify the table is accessible
SELECT COUNT(*) as total_records FROM user_profiles;
SELECT leetcode_id, display_name, total_solved FROM user_profiles LIMIT 5;
