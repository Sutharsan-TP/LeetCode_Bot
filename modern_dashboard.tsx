'use client'

import { useState, useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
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
  Activity
} from 'lucide-react'
import { getUserOverview, getSkillDistribution, getTopLanguages } from '@/lib/supabase'
import { UserCard } from '@/components/UserCard'
import { StatsCard } from '@/components/StatsCard'
import { SkillDistributionChart } from '@/components/SkillDistributionChart'
import { TopLanguagesChart } from '@/components/TopLanguagesChart'
import { UserOverview } from '@/lib/supabase'

type ViewMode = 'grid' | 'list'
type SortBy = 'total_solved' | 'current_streak' | 'overall_acceptance_rate' | 'display_name'
type SkillFilter = 'all' | 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert'

export default function Dashboard() {
  const [searchTerm, setSearchTerm] = useState('')
  const [viewMode, setViewMode] = useState<ViewMode>('grid')
  const [sortBy, setSortBy] = useState<SortBy>('total_solved')
  const [skillFilter, setSkillFilter] = useState<SkillFilter>('all')

  // Fetch data
  const { data: users = [], isLoading: usersLoading } = useQuery({
    queryKey: ['users'],
    queryFn: getUserOverview
  })

  const { data: skillDistribution = [] } = useQuery({
    queryKey: ['skillDistribution'],
    queryFn: getSkillDistribution
  })

  const { data: topLanguages = [] } = useQuery({
    queryKey: ['topLanguages'],
    queryFn: () => getTopLanguages(8)
  })

  // Calculate stats
  const stats = useMemo(() => {
    if (!users.length) return null

    const totalUsers = users.length
    const averageSolved = Math.round(users.reduce((sum, user) => sum + user.total_solved, 0) / totalUsers)
    const topPerformer = users.reduce((max, user) => 
      user.total_solved > max.total_solved ? user : max, users[0])
    const activeUsers = users.filter(user => user.last_7_days > 0).length

    return {
      totalUsers,
      averageSolved,
      topPerformer,
      activeUsers
    }
  }, [users])

  // Filter and sort users
  const filteredUsers = useMemo(() => {
    let filtered = users.filter(user => {
      const matchesSearch = user.display_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           user.leetcode_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           (user.school && user.school.toLowerCase().includes(searchTerm.toLowerCase()))
      
      const matchesSkill = skillFilter === 'all' || user.skill_level === skillFilter

      return matchesSearch && matchesSkill
    })

    // Sort users
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'total_solved':
          return b.total_solved - a.total_solved
        case 'current_streak':
          return b.current_streak - a.current_streak
        case 'overall_acceptance_rate':
          return b.overall_acceptance_rate - a.overall_acceptance_rate
        case 'display_name':
          return a.display_name.localeCompare(b.display_name)
        default:
          return 0
      }
    })

    return filtered
  }, [users, searchTerm, skillFilter, sortBy])

  if (usersLoading) {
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
      {/* Hero Section */}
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

          {/* Stats Overview */}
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
                value={stats.topPerformer.total_solved}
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

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Charts Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
          <SkillDistributionChart data={skillDistribution} />
          <TopLanguagesChart data={topLanguages} />
        </div>

        {/* Filters and Controls */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6 mb-8"
        >
          <div className="flex flex-col lg:flex-row gap-4 items-start lg:items-center justify-between">
            {/* Search */}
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

            {/* Filters */}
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

          {/* Results count */}
          <div className="mt-4 text-sm text-gray-400">
            Showing {filteredUsers.length} of {users.length} users
          </div>
        </motion.div>

        {/* Users Grid/List */}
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
                key={user.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: index * 0.05 }}
              >
                <UserCard user={user} viewMode={viewMode} />
              </motion.div>
            ))}
          </motion.div>
        </AnimatePresence>

        {/* No results */}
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
