// TypeScript interfaces for LeetCode analytics data

export interface User {
  leetcode_id: string;
  display_name: string;
  collected_at: string;
  data: UserData;
  error?: string;
}

export interface UserData {
  full_profile?: FullProfile;
  difficulty_analysis?: DifficultyAnalysis;
  heatmap?: HeatmapData;
  consistency_stats?: ConsistencyStats;
  recent_submissions?: RecentSubmission[];
}

export interface FullProfile {
  username: string;
  real_name?: string;
  avatar_url?: string;
  location?: string;
  company?: string;
  school?: string;
  ranking?: number;
  total_solved: number;
  total_available: number;
  overall_acceptance_rate: number;
  easy_solved: number;
  medium_solved: number;
  hard_solved: number;
  easy_total: number;
  medium_total: number;
  hard_total: number;
  easy_completion_rate: number;
  medium_completion_rate: number;
  hard_completion_rate: number;
  easy_acceptance_rate: number;
  medium_acceptance_rate: number;
  hard_acceptance_rate: number;
  total_submissions: number;
  language_stats?: Record<string, number>;
  tag_stats?: {
    fundamental?: Record<string, number>;
    intermediate?: Record<string, number>;
    advanced?: Record<string, number>;
  };
  badges?: Badge[];
  github_url?: string;
  linkedin_url?: string;
  twitter_url?: string;
  about_me?: string;
}

export interface Badge {
  name: string;
  displayName?: string;
  icon?: string;
}

export interface DifficultyAnalysis {
  skill_level: 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert';
  total_solved: number;
  difficulty_distribution: {
    easy: DifficultyStats;
    medium: DifficultyStats;
    hard: DifficultyStats;
  };
  overall_acceptance_rate: number;
  strengths: {
    strengths: string[];
    areas_to_improve: string[];
  };
  recommendations: {
    focus_areas: string[];
    goal: string;
  };
}

export interface DifficultyStats {
  solved: number;
  total: number;
  ratio: number;
  completion: number;
  acceptance_rate: number;
}

export interface HeatmapData {
  [timestamp: string]: number; // timestamp -> submission count
}

export interface ConsistencyStats {
  total_days_active: number;
  total_submissions: number;
  current_streak: number;
  max_streak: number;
  recent_activity: {
    last_7_days: number;
    last_30_days: number;
  };
  consistency_score: number;
  avg_submissions_per_active_day: number;
}

export interface RecentSubmission {
  id?: string;
  title: string;
  titleSlug: string;
  timestamp: string;
  statusDisplay: string;
  lang: string;
  runtime?: string;
  memory?: string;
  url?: string;
}

export interface Summary {
  total_users: number;
  successful_collections: number;
  failed_collections: number;
  skill_level_distribution: Record<string, number>;
  average_stats: {
    avg_total_solved: number;
    max_total_solved: number;
    min_total_solved: number;
  };
  top_performers: {
    by_total_solved: TopPerformer[];
  };
  generated_at: string;
}

export interface TopPerformer {
  display_name: string;
  leetcode_id: string;
  total_solved: number;
}

// Chart data interfaces
export interface ChartDataPoint {
  name: string;
  value: number;
  color?: string;
}

export interface HeatmapDay {
  date: string;
  count: number;
  level: number; // 0-4 for color intensity
}

export interface SkillLevelColor {
  Beginner: string;
  Intermediate: string;
  Advanced: string;
  Expert: string;
}

// Filter and sort options
export type SortOption = 'name' | 'total_solved' | 'skill_level' | 'consistency' | 'recent_activity';
export type FilterOption = 'all' | 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert';

// API response types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}

// Component props
export interface UserCardProps {
  user: User;
  compact?: boolean;
}

export interface DifficultyChartProps {
  data: DifficultyAnalysis;
  type?: 'donut' | 'bar' | 'radar';
}

export interface HeatmapProps {
  data: HeatmapData;
  year?: number;
  username: string;
}

export interface ConsistencyStatsProps {
  data: ConsistencyStats;
  showTrends?: boolean;
}

export interface LeaderboardProps {
  users: User[];
  sortBy: SortOption;
  limit?: number;
}

// Utility types
export type SkillLevel = DifficultyAnalysis['skill_level'];
export type UserWithValidData = User & { data: Required<UserData> };

// Constants
export const SKILL_LEVEL_COLORS: SkillLevelColor = {
  Beginner: '#10B981',    // Green
  Intermediate: '#F59E0B', // Yellow
  Advanced: '#EF4444',     // Red
  Expert: '#8B5CF6'        // Purple
};

export const DIFFICULTY_COLORS = {
  easy: '#10B981',     // Green
  medium: '#F59E0B',   // Yellow/Orange
  hard: '#EF4444'      // Red
};

export const HEATMAP_COLORS = {
  0: '#161B22',        // No activity
  1: '#0E4429',        // Light activity
  2: '#006D32',        // Medium activity
  3: '#26A641',        // High activity
  4: '#39D353'         // Very high activity
};
