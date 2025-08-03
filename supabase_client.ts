// lib/supabase.ts
import { createClient } from '@supabase/supabase-js'

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!

export const supabase = createClient(supabaseUrl, supabaseAnonKey)

// Database Types
export interface User {
  id: string
  leetcode_id: string
  display_name: string
  real_name?: string
  username?: string
  about_me?: string
  avatar_url?: string
  location?: string
  country?: string
  company?: string
  school?: string
  github_url?: string
  twitter_url?: string
  linkedin_url?: string
  star_rating?: number
  ranking?: number
  reputation: number
  created_at: string
  updated_at: string
}

export interface UserStatistics {
  id: string
  user_id: string
  easy_solved: number
  medium_solved: number
  hard_solved: number
  total_solved: number
  easy_submissions: number
  medium_submissions: number
  hard_submissions: number
  total_submissions: number
  easy_acceptance_rate: number
  medium_acceptance_rate: number
  hard_acceptance_rate: number
  overall_acceptance_rate: number
  easy_completion_rate: number
  medium_completion_rate: number
  hard_completion_rate: number
  easy_total: number
  medium_total: number
  hard_total: number
  total_available: number
  collected_at: string
}

export interface SkillAnalysis {
  id: string
  user_id: string
  skill_level: 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert'
  strengths: string[]
  areas_to_improve: string[]
  focus_areas: string[]
  goal: string
  analysis_date: string
}

export interface LanguageStatistics {
  id: string
  user_id: string
  language: string
  problem_count: number
  percentage: number
  created_at: string
}

export interface ActivityHeatmap {
  id: string
  user_id: string
  activity_date: string
  submission_count: number
  created_at: string
}

export interface ConsistencyStatistics {
  id: string
  user_id: string
  total_days_active: number
  total_submissions: number
  current_streak: number
  max_streak: number
  last_7_days: number
  last_30_days: number
  consistency_score: number
  avg_submissions_per_day: number
  last_activity_date?: string
  calculated_at: string
}

export interface UserBadge {
  id: string
  user_id: string
  badge_name: string
  badge_icon?: string
  creation_date?: string
  badge_type: string
  created_at: string
}

export interface UserOverview {
  id: string
  leetcode_id: string
  display_name: string
  real_name?: string
  avatar_url?: string
  school?: string
  company?: string
  star_rating?: number
  ranking?: number
  total_solved: number
  overall_acceptance_rate: number
  skill_level: string
  current_streak: number
  max_streak: number
  last_7_days: number
  last_30_days: number
  created_at: string
  updated_at: string
}

// API Functions
export const getUserOverview = async (): Promise<UserOverview[]> => {
  const { data, error } = await supabase
    .from('user_overview')
    .select('*')
    .order('total_solved', { ascending: false })

  if (error) throw error
  return data || []
}

export const getUserById = async (userId: string) => {
  const { data: user, error: userError } = await supabase
    .from('users')
    .select('*')
    .eq('id', userId)
    .single()

  if (userError) throw userError

  const { data: stats, error: statsError } = await supabase
    .from('user_statistics')
    .select('*')
    .eq('user_id', userId)
    .single()

  const { data: skill, error: skillError } = await supabase
    .from('skill_analysis')
    .select('*')
    .eq('user_id', userId)
    .single()

  const { data: consistency, error: consistencyError } = await supabase
    .from('consistency_statistics')
    .select('*')
    .eq('user_id', userId)
    .single()

  const { data: languages, error: languagesError } = await supabase
    .from('language_statistics')
    .select('*')
    .eq('user_id', userId)
    .order('problem_count', { ascending: false })

  const { data: badges, error: badgesError } = await supabase
    .from('user_badges')
    .select('*')
    .eq('user_id', userId)
    .order('creation_date', { ascending: false })

  const { data: heatmap, error: heatmapError } = await supabase
    .from('activity_heatmap')
    .select('*')
    .eq('user_id', userId)
    .order('activity_date', { ascending: false })

  return {
    user,
    stats: statsError ? null : stats,
    skill: skillError ? null : skill,
    consistency: consistencyError ? null : consistency,
    languages: languagesError ? [] : languages,
    badges: badgesError ? [] : badges,
    heatmap: heatmapError ? [] : heatmap
  }
}

export const getLeaderboard = async () => {
  const { data, error } = await supabase
    .from('leaderboard')
    .select('*')
    .limit(50)

  if (error) throw error
  return data || []
}

export const getSkillDistribution = async () => {
  const { data, error } = await supabase
    .rpc('get_skill_distribution')

  if (error) throw error
  return data || []
}

export const getTopLanguages = async (limit: number = 10) => {
  const { data, error } = await supabase
    .rpc('get_top_languages', { limit_count: limit })

  if (error) throw error
  return data || []
}
