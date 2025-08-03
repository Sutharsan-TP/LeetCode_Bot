-- Simple user_profiles table schema for LeetCode Analytics
-- This schema matches the frontend UserProfile interface

CREATE TABLE IF NOT EXISTS user_profiles (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    leetcode_id VARCHAR(100) UNIQUE NOT NULL,
    display_name VARCHAR(200) NOT NULL,
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    username VARCHAR(100) NOT NULL,
    real_name TEXT,
    about_me TEXT,
    avatar_url TEXT,
    location TEXT,
    company TEXT,
    school TEXT,
    star_rating DECIMAL(3,2),
    ranking INTEGER,
    reputation INTEGER DEFAULT 0,
    easy_solved INTEGER DEFAULT 0,
    medium_solved INTEGER DEFAULT 0,
    hard_solved INTEGER DEFAULT 0,
    total_solved INTEGER DEFAULT 0,
    easy_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    medium_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    hard_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    overall_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    language_stats JSONB DEFAULT '{}',
    skill_level VARCHAR(50) DEFAULT 'Beginner' CHECK (skill_level IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')),
    current_streak INTEGER DEFAULT 0,
    max_streak INTEGER DEFAULT 0,
    total_days_active INTEGER DEFAULT 0,
    last_7_days_activity INTEGER DEFAULT 0,
    last_30_days_activity INTEGER DEFAULT 0,
    easy_completion DECIMAL(8,5) DEFAULT 0,
    medium_completion DECIMAL(8,5) DEFAULT 0,
    hard_completion DECIMAL(8,5) DEFAULT 0,
    easy_difficulty_acceptance DECIMAL(8,5) DEFAULT 0,
    medium_difficulty_acceptance DECIMAL(8,5) DEFAULT 0,
    hard_difficulty_acceptance DECIMAL(8,5) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_user_profiles_leetcode_id ON user_profiles(leetcode_id);
CREATE INDEX IF NOT EXISTS idx_user_profiles_total_solved ON user_profiles(total_solved);
CREATE INDEX IF NOT EXISTS idx_user_profiles_skill_level ON user_profiles(skill_level);
CREATE INDEX IF NOT EXISTS idx_user_profiles_ranking ON user_profiles(ranking);

-- Enable RLS (Row Level Security)
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

-- Create policies for public read access
CREATE POLICY "Allow public read access" ON user_profiles FOR SELECT USING (true);

-- Create policies for authenticated insert/update
CREATE POLICY "Allow authenticated insert" ON user_profiles FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow authenticated update" ON user_profiles FOR UPDATE USING (true) WITH CHECK (true);

-- Create a function to automatically update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_user_profiles_updated_at BEFORE UPDATE ON user_profiles FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
