'use client';

import { User } from '@/types/leetcode';
import { Calendar, Code, TrendingUp, Award, ExternalLink } from 'lucide-react';
import Link from 'next/link';

interface UserCardProps {
  user: User;
  viewMode?: 'grid' | 'list';
}

export default function UserCard({ user, viewMode = 'grid' }: UserCardProps) {
  const profile = user.data?.full_profile;
  const analysis = user.data?.difficulty_analysis;
  const consistency = user.data?.consistency_stats;

  if (!analysis) {
    return (
      <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4">
        <div className="text-red-400 font-semibold">{user.display_name}</div>
        <div className="text-red-300 text-sm">Data unavailable</div>
      </div>
    );
  }

  const skillColors = {
    Beginner: 'from-green-500 to-green-600',
    Intermediate: 'from-yellow-500 to-orange-500',
    Advanced: 'from-red-500 to-red-600',
    Expert: 'from-purple-500 to-purple-600'
  };

  const skillBgColors = {
    Beginner: 'bg-green-500/10 border-green-500/20',
    Intermediate: 'bg-yellow-500/10 border-yellow-500/20',
    Advanced: 'bg-red-500/10 border-red-500/20',
    Expert: 'bg-purple-500/10 border-purple-500/20'
  };

  if (viewMode === 'list') {
    return (
      <div className="bg-black/20 backdrop-blur-md border border-white/10 rounded-xl p-4 hover:border-purple-500/30 transition-all duration-300">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            {/* Avatar */}
            {profile?.avatar_url && (
              <img
                src={profile.avatar_url}
                alt={user.display_name}
                className="w-12 h-12 rounded-full border-2 border-white/10"
              />
            )}
            
            {/* User Info */}
            <div>
              <h3 className="text-lg font-semibold text-white">{user.display_name}</h3>
              <p className="text-gray-400 text-sm">@{user.leetcode_id}</p>
            </div>
          </div>

          <div className="flex items-center space-x-8">
            {/* Stats */}
            <div className="hidden md:flex items-center space-x-6">
              <div className="text-center">
                <div className="text-lg font-bold text-green-400">{analysis.total_solved}</div>
                <div className="text-xs text-gray-400">Solved</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-blue-400">{analysis.overall_acceptance_rate.toFixed(1)}%</div>
                <div className="text-xs text-gray-400">Success</div>
              </div>
              <div className="text-center">
                <div className="text-lg font-bold text-purple-400">{consistency?.current_streak || 0}</div>
                <div className="text-xs text-gray-400">Streak</div>
              </div>
            </div>

            {/* Skill Level */}
            <div className={`px-3 py-1 rounded-full text-xs font-medium text-white ${skillBgColors[analysis.skill_level]} border`}>
              {analysis.skill_level}
            </div>

            {/* View Button */}
            <Link href={`/users/${user.leetcode_id}`}>
              <button className="p-2 hover:bg-white/10 rounded-lg transition-colors">
                <ExternalLink className="h-5 w-5 text-gray-400" />
              </button>
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="group bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6 hover:border-purple-500/30 transition-all duration-300 hover:scale-105">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          {profile?.avatar_url && (
            <img
              src={profile.avatar_url}
              alt={user.display_name}
              className="w-12 h-12 rounded-full border-2 border-white/10"
            />
          )}
          <div>
            <h3 className="text-lg font-semibold text-white group-hover:text-purple-300 transition-colors">
              {user.display_name}
            </h3>
            <p className="text-gray-400 text-sm">@{user.leetcode_id}</p>
          </div>
        </div>
        
        <div className={`px-3 py-1 rounded-full text-xs font-medium text-white bg-gradient-to-r ${skillColors[analysis.skill_level]}`}>
          {analysis.skill_level}
        </div>
      </div>

      {/* Key Stats */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="text-center">
          <div className="text-2xl font-bold text-green-400">{analysis.total_solved}</div>
          <div className="text-xs text-gray-400">Problems</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-400">{analysis.overall_acceptance_rate.toFixed(1)}%</div>
          <div className="text-xs text-gray-400">Success Rate</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-purple-400">{consistency?.current_streak || 0}</div>
          <div className="text-xs text-gray-400">Day Streak</div>
        </div>
      </div>

      {/* Difficulty Distribution */}
      <div className="space-y-3 mb-6">
        {/* Easy */}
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

        {/* Medium */}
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

        {/* Hard */}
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

      {/* Additional Info */}
      <div className="flex items-center justify-between text-sm text-gray-400 mb-4">
        <div className="flex items-center">
          <Calendar className="h-4 w-4 mr-1" />
          <span>{consistency?.total_days_active || 0} active days</span>
        </div>
        <div className="flex items-center">
          <TrendingUp className="h-4 w-4 mr-1" />
          <span>{consistency?.max_streak || 0} max streak</span>
        </div>
      </div>

      {/* Top Languages */}
      {profile?.language_stats && (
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

      {/* Action Buttons */}
      <div className="flex space-x-2">
        <Link href={`/users/${user.leetcode_id}`} className="flex-1">
          <button className="w-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-white py-2 px-4 rounded-xl transition-all duration-200 text-sm font-medium">
            View Details
          </button>
        </Link>
        <button 
          onClick={() => window.open(`https://leetcode.com/${user.leetcode_id}`, '_blank')}
          className="bg-white/5 hover:bg-white/10 text-gray-300 py-2 px-3 rounded-xl transition-colors border border-white/10"
        >
          <ExternalLink className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}
