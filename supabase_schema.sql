-- LeetCode Analytics Database Schema for Supabase
-- This schema is designed to store comprehensive LeetCode user analytics data

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table - Core user information
CREATE TABLE users (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    leetcode_id VARCHAR(100) UNIQUE NOT NULL,
    display_name VARCHAR(200) NOT NULL,
    real_name VARCHAR(200),
    username VARCHAR(100),
    about_me TEXT,
    avatar_url TEXT,
    location VARCHAR(200),
    country VARCHAR(100),
    company VARCHAR(200),
    school VARCHAR(200),
    github_url TEXT,
    twitter_url TEXT,
    linkedin_url TEXT,
    star_rating DECIMAL(3,2),
    ranking INTEGER,
    reputation INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User Statistics table - Core problem-solving stats
CREATE TABLE user_statistics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    easy_solved INTEGER DEFAULT 0,
    medium_solved INTEGER DEFAULT 0,
    hard_solved INTEGER DEFAULT 0,
    total_solved INTEGER DEFAULT 0,
    easy_submissions INTEGER DEFAULT 0,
    medium_submissions INTEGER DEFAULT 0,
    hard_submissions INTEGER DEFAULT 0,
    total_submissions INTEGER DEFAULT 0,
    easy_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    medium_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    hard_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    overall_acceptance_rate DECIMAL(8,5) DEFAULT 0,
    easy_completion_rate DECIMAL(8,5) DEFAULT 0,
    medium_completion_rate DECIMAL(8,5) DEFAULT 0,
    hard_completion_rate DECIMAL(8,5) DEFAULT 0,
    easy_total INTEGER DEFAULT 0,
    medium_total INTEGER DEFAULT 0,
    hard_total INTEGER DEFAULT 0,
    total_available INTEGER DEFAULT 0,
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id)
);

-- Skill Analysis table - AI-generated insights
CREATE TABLE skill_analysis (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    skill_level VARCHAR(20) NOT NULL CHECK (skill_level IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')),
    strengths TEXT[],
    areas_to_improve TEXT[],
    focus_areas TEXT[],
    goal TEXT,
    analysis_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id)
);

-- Language Statistics table - Programming language usage
CREATE TABLE language_statistics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    language VARCHAR(50) NOT NULL,
    problem_count INTEGER NOT NULL DEFAULT 0,
    percentage DECIMAL(5,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, language)
);

-- Activity Heatmap table - Daily submission tracking
CREATE TABLE activity_heatmap (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    activity_date DATE NOT NULL,
    submission_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, activity_date)
);

-- Consistency Statistics table - Streak and consistency metrics
CREATE TABLE consistency_statistics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    total_days_active INTEGER DEFAULT 0,
    total_submissions INTEGER DEFAULT 0,
    current_streak INTEGER DEFAULT 0,
    max_streak INTEGER DEFAULT 0,
    last_7_days INTEGER DEFAULT 0,
    last_30_days INTEGER DEFAULT 0,
    consistency_score DECIMAL(5,2) DEFAULT 0,
    avg_submissions_per_day DECIMAL(8,3) DEFAULT 0,
    last_activity_date DATE,
    calculated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id)
);

-- Badges table - LeetCode achievements
CREATE TABLE user_badges (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    badge_name VARCHAR(200) NOT NULL,
    badge_icon TEXT,
    creation_date DATE,
    badge_type VARCHAR(50) DEFAULT 'achievement',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Data Collection Log table - Track when data was collected
CREATE TABLE data_collection_log (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    collection_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('success', 'failed', 'partial')),
    error_message TEXT,
    data_points_collected INTEGER DEFAULT 0,
    collection_duration_ms INTEGER,
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX idx_users_leetcode_id ON users(leetcode_id);
CREATE INDEX idx_users_display_name ON users(display_name);
CREATE INDEX idx_user_statistics_total_solved ON user_statistics(total_solved DESC);
CREATE INDEX idx_user_statistics_skill_level ON skill_analysis(skill_level);
CREATE INDEX idx_activity_heatmap_date ON activity_heatmap(activity_date);
CREATE INDEX idx_activity_heatmap_user_date ON activity_heatmap(user_id, activity_date);
CREATE INDEX idx_language_stats_user ON language_statistics(user_id, problem_count DESC);
CREATE INDEX idx_consistency_streak ON consistency_statistics(current_streak DESC, max_streak DESC);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add trigger to users table
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- RLS (Row Level Security) policies
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_statistics ENABLE ROW LEVEL SECURITY;
ALTER TABLE skill_analysis ENABLE ROW LEVEL SECURITY;
ALTER TABLE language_statistics ENABLE ROW LEVEL SECURITY;
ALTER TABLE activity_heatmap ENABLE ROW LEVEL SECURITY;
ALTER TABLE consistency_statistics ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_badges ENABLE ROW LEVEL SECURITY;
ALTER TABLE data_collection_log ENABLE ROW LEVEL SECURITY;

-- Allow read access to all tables (adjust based on your auth requirements)
CREATE POLICY "Allow read access" ON users FOR SELECT USING (true);
CREATE POLICY "Allow read access" ON user_statistics FOR SELECT USING (true);
CREATE POLICY "Allow read access" ON skill_analysis FOR SELECT USING (true);
CREATE POLICY "Allow read access" ON language_statistics FOR SELECT USING (true);
CREATE POLICY "Allow read access" ON activity_heatmap FOR SELECT USING (true);
CREATE POLICY "Allow read access" ON consistency_statistics FOR SELECT USING (true);
CREATE POLICY "Allow read access" ON user_badges FOR SELECT USING (true);
CREATE POLICY "Allow read access" ON data_collection_log FOR SELECT USING (true);

-- Views for easier data access
CREATE VIEW user_overview AS
SELECT 
    u.id,
    u.leetcode_id,
    u.display_name,
    u.real_name,
    u.avatar_url,
    u.school,
    u.company,
    u.star_rating,
    u.ranking,
    us.total_solved,
    us.overall_acceptance_rate,
    sa.skill_level,
    cs.current_streak,
    cs.max_streak,
    cs.last_7_days,
    cs.last_30_days,
    u.created_at,
    u.updated_at
FROM users u
LEFT JOIN user_statistics us ON u.id = us.user_id
LEFT JOIN skill_analysis sa ON u.id = sa.user_id
LEFT JOIN consistency_statistics cs ON u.id = cs.user_id;

CREATE VIEW leaderboard AS
SELECT 
    u.leetcode_id,
    u.display_name,
    u.avatar_url,
    us.total_solved,
    us.overall_acceptance_rate,
    sa.skill_level,
    cs.current_streak,
    RANK() OVER (ORDER BY us.total_solved DESC) as rank_by_solved,
    RANK() OVER (ORDER BY cs.current_streak DESC) as rank_by_streak
FROM users u
JOIN user_statistics us ON u.id = us.user_id
LEFT JOIN skill_analysis sa ON u.id = sa.user_id
LEFT JOIN consistency_statistics cs ON u.id = cs.user_id
ORDER BY us.total_solved DESC;

-- Functions for analytics
CREATE OR REPLACE FUNCTION get_skill_distribution()
RETURNS TABLE(skill_level VARCHAR, user_count BIGINT) AS $$
BEGIN
    RETURN QUERY
    SELECT sa.skill_level, COUNT(*) as user_count
    FROM skill_analysis sa
    GROUP BY sa.skill_level
    ORDER BY user_count DESC;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_top_languages(limit_count INTEGER DEFAULT 10)
RETURNS TABLE(language VARCHAR, total_problems BIGINT, user_count BIGINT) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        ls.language,
        SUM(ls.problem_count) as total_problems,
        COUNT(DISTINCT ls.user_id) as user_count
    FROM language_statistics ls
    GROUP BY ls.language
    ORDER BY total_problems DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;
