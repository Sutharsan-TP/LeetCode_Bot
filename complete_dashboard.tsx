'use client'

import { useState, useMemo, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Search, 
  Filter, 
  LayoutGrid, 
  List, 
  TrendingUp, 
  Users, 
  Award, 
  Code,
  Calendar,
  Star,
  Trophy,
  Target,
  Activity,
  ExternalLink,
  GraduationCap,
  Building
} from 'lucide-react'

interface UserData {
  leetcode_id: string
  display_name: string
  collected_at: string
  data: {
    full_profile: {
      username: string
      real_name?: string
      about_me?: string
      avatar_url?: string
      location?: string
      company?: string
      school?: string
      star_rating?: number
      ranking?: number
      reputation: number
      easy_solved: number
      medium_solved: number
      hard_solved: number
      total_solved: number
      easy_acceptance_rate: number
      medium_acceptance_rate: number
      hard_acceptance_rate: number
      overall_acceptance_rate: number
      language_stats?: Record<string, number>
    }
    difficulty_analysis: {
      skill_level: 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert'
      total_solved: number
      difficulty_distribution: {
        easy: { solved: number; completion: number; acceptance_rate: number }
        medium: { solved: number; completion: number; acceptance_rate: number }
        hard: { solved: number; completion: number; acceptance_rate: number }
      }
      overall_acceptance_rate: number
    }
    consistency_stats: {
      current_streak: number
      max_streak: number
      total_days_active: number
      recent_activity: {
        last_7_days: number
        last_30_days: number
      }
    }
  }
}

type ViewMode = 'grid' | 'list'
type SortBy = 'total_solved' | 'current_streak' | 'overall_acceptance_rate' | 'display_name'
type SkillFilter = 'all' | 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert'

const skillColors = {
  'Beginner': 'from-green-500 to-green-600',
  'Intermediate': 'from-yellow-500 to-orange-500',
  'Advanced': 'from-red-500 to-red-600',
  'Expert': 'from-purple-500 to-purple-600'
}

const skillBgColors = {
  'Beginner': 'bg-green-500/10 border-green-500/20',
  'Intermediate': 'bg-yellow-500/10 border-yellow-500/20',
  'Advanced': 'bg-red-500/10 border-red-500/20',
  'Expert': 'bg-purple-500/10 border-purple-500/20'
}

function StatsCard({ title, value, subtitle, icon: Icon, gradient }: {
  title: string
  value: number | string
  subtitle?: string
  icon: any
  gradient: string
}) {
  return (
    <motion.div
      whileHover={{ scale: 1.02, y: -5 }}
      className="bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6 relative overflow-hidden group"
    >
      <div className={`absolute inset-0 bg-gradient-to-br ${gradient} opacity-0 group-hover:opacity-10 transition-opacity duration-300`} />
      
      <div className="relative z-10">
        <div className="flex items-center justify-between mb-4">
          <div className={`p-3 rounded-xl bg-gradient-to-br ${gradient} shadow-lg`}>
            <Icon className="h-6 w-6 text-white" />
          </div>
        </div>
        
        <div className="space-y-1">
          <p className="text-sm text-gray-400 font-medium">{title}</p>
          <p className="text-3xl font-bold text-white">{typeof value === 'number' ? value.toLocaleString() : value}</p>
          {subtitle && (
            <p className="text-sm text-gray-300 truncate">{subtitle}</p>
          )}
        </div>
      </div>
    </motion.div>
  )
}

function UserCard({ user, viewMode = 'grid' }: { user: UserData; viewMode?: ViewMode }) {
  const profile = user.data.full_profile
  const analysis = user.data.difficulty_analysis
  const consistency = user.data.consistency_stats

  if (viewMode === 'list') {
    return (
      <motion.div
        whileHover={{ scale: 1.01 }}
        className="bg-black/20 backdrop-blur-md border border-white/10 rounded-xl p-4 hover:border-purple-500/30 transition-all duration-300"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            {profile.avatar_url && (
              <img
                src={profile.avatar_url}
                alt={user.display_name}
                className="w-12 h-12 rounded-full border-2 border-white/10 object-cover"
              />
            )}
            
            <div>
              <h3 className="text-lg font-semibold text-white">{user.display_name}</h3>
              <div className="flex items-center space-x-2 text-sm text-gray-400">
                <span>@{user.leetcode_id}</span>
                {profile.ranking && (
                  <>
                    <span>•</span>
                    <span>#{profile.ranking.toLocaleString()}</span>
                  </>
                )}
              </div>
            </div>
          </div>

          <div className="flex items-center space-x-8">
            <div className="hidden md:flex items-center space-x-6">
              <div className="text-center">
                <div className="text-lg font-bold text-green-400">{profile.total_solved}</div>
                <div className="text-xs text-gray-400">Solved</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-blue-400">{profile.overall_acceptance_rate.toFixed(1)}%</div>
                <div className="text-xs text-gray-400">Success</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-purple-400">{consistency.current_streak}</div>
                <div className="text-xs text-gray-400">Streak</div>
              </div>
            </div>

            <div className={`px-3 py-1 rounded-full text-xs font-medium text-white ${skillBgColors[analysis.skill_level]} border`}>
              {analysis.skill_level}
            </div>

            <button 
              onClick={() => window.open(`https://leetcode.com/${user.leetcode_id}`, '_blank')}
              className="p-2 hover:bg-white/10 rounded-lg transition-colors"
            >
              <ExternalLink className="h-5 w-5 text-gray-400" />
            </button>
          </div>
        </div>
      </motion.div>
    )
  }

  return (
    <motion.div
      whileHover={{ scale: 1.02, y: -5 }}
      className="group bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6 hover:border-purple-500/30 transition-all duration-300"
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          {profile.avatar_url && (
            <img
              src={profile.avatar_url}
              alt={user.display_name}
              className="w-12 h-12 rounded-full border-2 border-white/10 object-cover"
            />
          )}
          <div>
            <h3 className="text-lg font-semibold text-white group-hover:text-purple-300 transition-colors">
              {user.display_name}
            </h3>
            <p className="text-gray-400 text-sm">@{user.leetcode_id}</p>
            {profile.ranking && (
              <p className="text-gray-500 text-xs">Rank #{profile.ranking.toLocaleString()}</p>
            )}
          </div>
        </div>
        
        <div className={`px-3 py-1 rounded-full text-xs font-medium text-white bg-gradient-to-r ${skillColors[analysis.skill_level]}`}>
          {analysis.skill_level}
        </div>
      </div>

      <div className="space-y-2 mb-4 text-sm text-gray-400">
        {profile.school && (
          <div className="flex items-center">
            <GraduationCap className="h-4 w-4 mr-2" />
            <span className="truncate">{profile.school}</span>
          </div>
        )}
        {profile.company && (
          <div className="flex items-center">
            <Building className="h-4 w-4 mr-2" />
            <span className="truncate">{profile.company}</span>
          </div>
        )}
        {profile.star_rating && (
          <div className="flex items-center">
            <Star className="h-4 w-4 mr-2 fill-yellow-400 text-yellow-400" />
            <span>{profile.star_rating}/5</span>
          </div>
        )}
      </div>

      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="text-center">
          <div className="text-2xl font-bold text-green-400">{profile.total_solved}</div>
          <div className="text-xs text-gray-400">Problems</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-400">{profile.overall_acceptance_rate.toFixed(1)}%</div>
          <div className="text-xs text-gray-400">Success Rate</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-purple-400">{consistency.current_streak}</div>
          <div className="text-xs text-gray-400">Day Streak</div>
        </div>
      </div>

      <div className="space-y-3 mb-6">
        <div className="flex items-center justify-between text-sm">
          <span className="text-green-400 flex items-center">
            <div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>
            Easy
          </span>
          <span className="text-white font-medium">{analysis.difficulty_distribution.easy.solved}</span>
        </div>
        <div className="w-full bg-gray-700/50 rounded-full h-2">
          <div 
            className="bg-gradient-to-r from-green-400 to-green-500 h-2 rounded-full transition-all duration-500" 
            style={{ width: `${Math.min(analysis.difficulty_distribution.easy.completion, 100)}%` }}
          ></div>
        </div>

        <div className="flex items-center justify-between text-sm">
          <span className="text-yellow-400 flex items-center">
            <div className="w-2 h-2 bg-yellow-400 rounded-full mr-2"></div>
            Medium
          </span>
          <span className="text-white font-medium">{analysis.difficulty_distribution.medium.solved}</span>
        </div>
        <div className="w-full bg-gray-700/50 rounded-full h-2">
          <div 
            className="bg-gradient-to-r from-yellow-400 to-orange-500 h-2 rounded-full transition-all duration-500" 
            style={{ width: `${Math.min(analysis.difficulty_distribution.medium.completion, 100)}%` }}
          ></div>
        </div>

        <div className="flex items-center justify-between text-sm">
          <span className="text-red-400 flex items-center">
            <div className="w-2 h-2 bg-red-400 rounded-full mr-2"></div>
            Hard
          </span>
          <span className="text-white font-medium">{analysis.difficulty_distribution.hard.solved}</span>
        </div>
        <div className="w-full bg-gray-700/50 rounded-full h-2">
          <div 
            className="bg-gradient-to-r from-red-400 to-red-500 h-2 rounded-full transition-all duration-500" 
            style={{ width: `${Math.min(analysis.difficulty_distribution.hard.completion, 100)}%` }}
          ></div>
        </div>
      </div>

      <div className="flex items-center justify-between text-sm text-gray-400 mb-4">
        <div className="flex items-center">
          <Calendar className="h-4 w-4 mr-1" />
          <span>Last 7 days: {consistency.recent_activity.last_7_days}</span>
        </div>
        <div className="flex items-center">
          <TrendingUp className="h-4 w-4 mr-1" />
          <span>Max: {consistency.max_streak}</span>
        </div>
      </div>

      {profile.language_stats && (
        <div className="mb-4">
          <div className="text-sm text-gray-400 mb-2">Top Languages</div>
          <div className="flex flex-wrap gap-2">
            {Object.entries(profile.language_stats)
              .sort(([,a], [,b]) => b - a)
              .slice(0, 3)
              .map(([lang, count]) => (
                <span 
                  key={lang}
                  className="px-2 py-1 bg-white/5 rounded text-xs text-gray-300 border border-white/10"
                >
                  {lang} ({count})
                </span>
              ))}
          </div>
        </div>
      )}

      <button 
        onClick={() => window.open(`https://leetcode.com/${user.leetcode_id}`, '_blank')}
        className="w-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-white py-2 px-4 rounded-xl transition-all duration-200 text-sm font-medium flex items-center justify-center space-x-2"
      >
        <span>View Profile</span>
        <ExternalLink className="h-4 w-4" />
      </button>
    </motion.div>
  )
}

export default function Dashboard() {
  const [users, setUsers] = useState<UserData[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [viewMode, setViewMode] = useState<ViewMode>('grid')
  const [sortBy, setSortBy] = useState<SortBy>('total_solved')
  const [skillFilter, setSkillFilter] = useState<SkillFilter>('all')

  useEffect(() => {
    const loadData = async () => {
      try {
        const response = await fetch('/users_analytics.json')
        const data = await response.json()
        setUsers(data)
      } catch (error) {
        console.error('Error loading user data:', error)
      } finally {
        setIsLoading(false)
      }
    }

    loadData()
  }, [])

  const stats = useMemo(() => {
    if (!users.length) return null

    const totalUsers = users.length
    const averageSolved = Math.round(users.reduce((sum, user) => sum + user.data.full_profile.total_solved, 0) / totalUsers)
    const topPerformer = users.reduce((max, user) => 
      user.data.full_profile.total_solved > max.data.full_profile.total_solved ? user : max, users[0])
    const activeUsers = users.filter(user => user.data.consistency_stats.recent_activity.last_7_days > 0).length

    return {
      totalUsers,
      averageSolved,
      topPerformer,
      activeUsers
    }
  }, [users])

  const filteredUsers = useMemo(() => {
    let filtered = users.filter(user => {
      const profile = user.data.full_profile
      const analysis = user.data.difficulty_analysis
      
      const matchesSearch = user.display_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           user.leetcode_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           (profile.school && profile.school.toLowerCase().includes(searchTerm.toLowerCase()))
      
      const matchesSkill = skillFilter === 'all' || analysis.skill_level === skillFilter

      return matchesSearch && matchesSkill
    })

    filtered.sort((a, b) => {
      const aProfile = a.data.full_profile
      const bProfile = b.data.full_profile
      const aConsistency = a.data.consistency_stats
      const bConsistency = b.data.consistency_stats

      switch (sortBy) {
        case 'total_solved':
          return bProfile.total_solved - aProfile.total_solved
        case 'current_streak':
          return bConsistency.current_streak - aConsistency.current_streak
        case 'overall_acceptance_rate':
          return bProfile.overall_acceptance_rate - aProfile.overall_acceptance_rate
        case 'display_name':
          return a.display_name.localeCompare(b.display_name)
        default:
          return 0
      }
    })

    return filtered
  }, [users, searchTerm, skillFilter, sortBy])

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
          className="w-16 h-16 border-4 border-purple-500 border-t-transparent rounded-full"
        />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="relative overflow-hidden bg-gradient-to-r from-purple-900/50 via-blue-900/50 to-indigo-900/50 backdrop-blur-sm">
        <div className="absolute inset-0 bg-[url('/grid.svg')] bg-center [mask-image:linear-gradient(180deg,white,rgba(255,255,255,0))]" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <h1 className="text-4xl md:text-6xl font-bold text-white mb-4">
              LeetCode Analytics
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400">
                {" "}Dashboard
              </span>
            </h1>
            <p className="text-xl text-gray-300 mb-8 max-w-3xl mx-auto">
              Comprehensive analytics and insights for your coding journey. Track progress, 
              analyze performance, and discover growth opportunities.
            </p>
          </motion.div>

          {stats && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-12"
            >
              <StatsCard
                title="Total Users"
                value={stats.totalUsers}
                icon={Users}
                gradient="from-blue-500 to-blue-600"
              />
              <StatsCard
                title="Average Solved"
                value={stats.averageSolved}
                icon={TrendingUp}
                gradient="from-green-500 to-green-600"
              />
              <StatsCard
                title="Top Performer"
                value={stats.topPerformer.data.full_profile.total_solved}
                subtitle={stats.topPerformer.display_name}
                icon={Trophy}
                gradient="from-yellow-500 to-orange-500"
              />
              <StatsCard
                title="Active This Week"
                value={stats.activeUsers}
                icon={Activity}
                gradient="from-purple-500 to-purple-600"
              />
            </motion.div>
          )}
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6 mb-8"
        >
          <div className="flex flex-col lg:flex-row gap-4 items-start lg:items-center justify-between">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search users, schools, or IDs..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-400 focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-colors"
              />
            </div>

            <div className="flex flex-wrap gap-4 items-center">
              <select
                value={skillFilter}
                onChange={(e) => setSkillFilter(e.target.value as SkillFilter)}
                className="bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-white focus:border-purple-500 focus:ring-1 focus:ring-purple-500"
              >
                <option value="all">All Skills</option>
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Advanced">Advanced</option>
                <option value="Expert">Expert</option>
              </select>

              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as SortBy)}
                className="bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-white focus:border-purple-500 focus:ring-1 focus:ring-purple-500"
              >
                <option value="total_solved">Problems Solved</option>
                <option value="current_streak">Current Streak</option>
                <option value="overall_acceptance_rate">Acceptance Rate</option>
                <option value="display_name">Name</option>
              </select>

              <div className="flex bg-white/5 border border-white/10 rounded-xl p-1">
                <button
                  onClick={() => setViewMode('grid')}
                  className={`p-2 rounded-lg transition-colors ${
                    viewMode === 'grid' 
                      ? 'bg-purple-500 text-white' 
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  <LayoutGrid className="h-5 w-5" />
                </button>
                <button
                  onClick={() => setViewMode('list')}
                  className={`p-2 rounded-lg transition-colors ${
                    viewMode === 'list' 
                      ? 'bg-purple-500 text-white' 
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  <List className="h-5 w-5" />
                </button>
              </div>
            </div>
          </div>

          <div className="mt-4 text-sm text-gray-400">
            Showing {filteredUsers.length} of {users.length} users
          </div>
        </motion.div>

        <AnimatePresence mode="wait">
          <motion.div
            key={`${viewMode}-${sortBy}-${skillFilter}`}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.4 }}
            className={
              viewMode === 'grid'
                ? 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6'
                : 'space-y-4'
            }
          >
            {filteredUsers.map((user, index) => (
              <motion.div
                key={user.leetcode_id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: index * 0.05 }}
              >
                <UserCard user={user} viewMode={viewMode} />
              </motion.div>
            ))}
          </motion.div>
        </AnimatePresence>

        {filteredUsers.length === 0 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-16"
          >
            <div className="text-gray-400 text-lg">No users found matching your criteria</div>
          </motion.div>
        )}
      </div>
    </div>
  )
}
