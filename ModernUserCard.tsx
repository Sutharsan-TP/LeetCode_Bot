'use client'

import { motion } from 'framer-motion'
import { 
  ExternalLink, 
  Calendar, 
  TrendingUp, 
  Award, 
  Code,
  Star,
  MapPin,
  Building,
  GraduationCap
} from 'lucide-react'
import { UserOverview } from '@/lib/supabase'
import Link from 'next/link'

interface UserCardProps {
  user: UserOverview
  viewMode?: 'grid' | 'list'
}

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

export function UserCard({ user, viewMode = 'grid' }: UserCardProps) {
  if (viewMode === 'list') {
    return (
      <motion.div
        whileHover={{ scale: 1.01 }}
        className="bg-black/20 backdrop-blur-md border border-white/10 rounded-xl p-4 hover:border-purple-500/30 transition-all duration-300"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            {/* Avatar */}
            {user.avatar_url && (
              <img
                src={user.avatar_url}
                alt={user.display_name}
                className="w-12 h-12 rounded-full border-2 border-white/10 object-cover"
              />
            )}
            
            {/* User Info */}
            <div>
              <h3 className="text-lg font-semibold text-white">{user.display_name}</h3>
              <div className="flex items-center space-x-2 text-sm text-gray-400">
                <span>@{user.leetcode_id}</span>
                {user.ranking && (
                  <>
                    <span>•</span>
                    <span>#{user.ranking.toLocaleString()}</span>
                  </>
                )}
              </div>
            </div>
          </div>

          <div className="flex items-center space-x-8">
            {/* Stats */}
            <div className="hidden md:flex items-center space-x-6">
              <div className="text-center">
                <div className="text-lg font-bold text-green-400">{user.total_solved}</div>
                <div className="text-xs text-gray-400">Solved</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-blue-400">{user.overall_acceptance_rate.toFixed(1)}%</div>
                <div className="text-xs text-gray-400">Success</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-purple-400">{user.current_streak}</div>
                <div className="text-xs text-gray-400">Streak</div>
              </div>
            </div>

            {/* Skill Level */}
            <div className={`px-3 py-1 rounded-full text-xs font-medium text-white ${skillBgColors[user.skill_level as keyof typeof skillBgColors]} border`}>
              {user.skill_level}
            </div>

            {/* View Button */}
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
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          {user.avatar_url && (
            <img
              src={user.avatar_url}
              alt={user.display_name}
              className="w-12 h-12 rounded-full border-2 border-white/10 object-cover"
            />
          )}
          <div>
            <h3 className="text-lg font-semibold text-white group-hover:text-purple-300 transition-colors">
              {user.display_name}
            </h3>
            <p className="text-gray-400 text-sm">@{user.leetcode_id}</p>
            {user.ranking && (
              <p className="text-gray-500 text-xs">Rank #{user.ranking.toLocaleString()}</p>
            )}
          </div>
        </div>
        
        <div className={`px-3 py-1 rounded-full text-xs font-medium text-white bg-gradient-to-r ${skillColors[user.skill_level as keyof typeof skillColors]}`}>
          {user.skill_level}
        </div>
      </div>

      {/* User Details */}
      <div className="space-y-2 mb-4 text-sm text-gray-400">
        {user.school && (
          <div className="flex items-center">
            <GraduationCap className="h-4 w-4 mr-2" />
            <span className="truncate">{user.school}</span>
          </div>
        )}
        {user.company && (
          <div className="flex items-center">
            <Building className="h-4 w-4 mr-2" />
            <span className="truncate">{user.company}</span>
          </div>
        )}
        {user.star_rating && (
          <div className="flex items-center">
            <Star className="h-4 w-4 mr-2 fill-yellow-400 text-yellow-400" />
            <span>{user.star_rating}/5</span>
          </div>
        )}
      </div>

      {/* Key Stats */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="text-center">
          <div className="text-2xl font-bold text-green-400">{user.total_solved}</div>
          <div className="text-xs text-gray-400">Problems</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-400">{user.overall_acceptance_rate.toFixed(1)}%</div>
          <div className="text-xs text-gray-400">Success Rate</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-purple-400">{user.current_streak}</div>
          <div className="text-xs text-gray-400">Day Streak</div>
        </div>
      </div>

      {/* Activity Stats */}
      <div className="flex items-center justify-between text-sm text-gray-400 mb-4">
        <div className="flex items-center">
          <Calendar className="h-4 w-4 mr-1" />
          <span>Last 7 days: {user.last_7_days}</span>
        </div>
        <div className="flex items-center">
          <TrendingUp className="h-4 w-4 mr-1" />
          <span>Max: {user.max_streak}</span>
        </div>
      </div>

      {/* Action Button */}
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
