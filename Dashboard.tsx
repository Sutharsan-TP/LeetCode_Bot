'use client';

import { useState, useEffect } from 'react';
import { Search, Filter, TrendingUp, Users, Award, Activity } from 'lucide-react';
import { User, Summary } from '@/types/leetcode';
import UserCard from '@/components/UserCard';
import SummaryStats from '@/components/SummaryStats';
import Leaderboard from '@/components/Leaderboard';

type SortOption = 'name' | 'total_solved' | 'skill_level' | 'consistency';
type FilterOption = 'all' | 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert';

export default function Dashboard() {
  const [users, setUsers] = useState<User[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [skillFilter, setSkillFilter] = useState<FilterOption>('all');
  const [sortBy, setSortBy] = useState<SortOption>('total_solved');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [usersResponse, summaryResponse] = await Promise.all([
        fetch('/data/all_users_data.json'),
        fetch('/data/summary.json')
      ]);

      const usersData = await usersResponse.json();
      const summaryData = await summaryResponse.json();

      setUsers(usersData);
      setSummary(summaryData);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredAndSortedUsers = users
    .filter(user => {
      // Filter by search term
      if (searchTerm) {
        const term = searchTerm.toLowerCase();
        if (!user.display_name.toLowerCase().includes(term) && 
            !user.leetcode_id.toLowerCase().includes(term)) {
          return false;
        }
      }

      // Filter by skill level
      if (skillFilter !== 'all') {
        const skillLevel = user.data?.difficulty_analysis?.skill_level;
        if (skillLevel !== skillFilter) return false;
      }

      // Only show users with valid data
      return !user.error && user.data?.difficulty_analysis;
    })
    .sort((a, b) => {
      const getSkillValue = (skill: string) => {
        const order = { Expert: 4, Advanced: 3, Intermediate: 2, Beginner: 1 };
        return order[skill as keyof typeof order] || 0;
      };

      switch (sortBy) {
        case 'name':
          return a.display_name.localeCompare(b.display_name);
        case 'total_solved':
          const aTotal = a.data?.difficulty_analysis?.total_solved || 0;
          const bTotal = b.data?.difficulty_analysis?.total_solved || 0;
          return bTotal - aTotal;
        case 'skill_level':
          const aSkill = getSkillValue(a.data?.difficulty_analysis?.skill_level || 'Beginner');
          const bSkill = getSkillValue(b.data?.difficulty_analysis?.skill_level || 'Beginner');
          return bSkill - aSkill;
        case 'consistency':
          const aConsistency = a.data?.consistency_stats?.consistency_score || 0;
          const bConsistency = b.data?.consistency_stats?.consistency_score || 0;
          return bConsistency - aConsistency;
        default:
          return 0;
      }
    });

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-white mx-auto mb-4"></div>
          <div className="text-white text-xl font-semibold">Loading Analytics...</div>
          <div className="text-gray-300 text-sm mt-2">Fetching data for all users</div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="bg-black/20 backdrop-blur-md border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold text-white mb-2">
                LeetCode Analytics Dashboard
              </h1>
              <p className="text-gray-300">
                Comprehensive insights for {filteredAndSortedUsers.length} developers
              </p>
            </div>
            <div className="hidden md:flex items-center space-x-6">
              <div className="flex items-center text-white">
                <Users className="h-5 w-5 mr-2" />
                <span className="font-semibold">{users.length} Total Users</span>
              </div>
              <div className="flex items-center text-green-400">
                <Activity className="h-5 w-5 mr-2" />
                <span className="font-semibold">Live Data</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Summary Statistics */}
        {summary && (
          <div className="mb-8">
            <SummaryStats summary={summary} />
          </div>
        )}

        {/* Search and Filters */}
        <div className="bg-black/20 backdrop-blur-md rounded-2xl p-6 mb-8 border border-white/10">
          <div className="flex flex-col lg:flex-row gap-4 items-center">
            {/* Search */}
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search users..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              />
            </div>

            {/* Skill Filter */}
            <div className="relative">
              <select
                value={skillFilter}
                onChange={(e) => setSkillFilter(e.target.value as FilterOption)}
                className="appearance-none bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500 min-w-[150px]"
              >
                <option value="all">All Levels</option>
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Advanced">Advanced</option>
                <option value="Expert">Expert</option>
              </select>
              <Filter className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4 pointer-events-none" />
            </div>

            {/* Sort Options */}
            <div className="relative">
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as SortOption)}
                className="appearance-none bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-purple-500 min-w-[150px]"
              >
                <option value="total_solved">Total Solved</option>
                <option value="skill_level">Skill Level</option>
                <option value="consistency">Consistency</option>
                <option value="name">Name</option>
              </select>
              <TrendingUp className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4 pointer-events-none" />
            </div>

            {/* View Mode Toggle */}
            <div className="flex items-center bg-white/5 rounded-xl p-1 border border-white/10">
              <button
                onClick={() => setViewMode('grid')}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  viewMode === 'grid' 
                    ? 'bg-purple-600 text-white' 
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                Grid
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  viewMode === 'list' 
                    ? 'bg-purple-600 text-white' 
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                List
              </button>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 xl:grid-cols-4 gap-8">
          {/* Users Grid/List */}
          <div className="xl:col-span-3">
            {filteredAndSortedUsers.length === 0 ? (
              <div className="text-center py-16">
                <div className="text-gray-400 text-lg mb-2">No users found</div>
                <div className="text-gray-500 text-sm">Try adjusting your search or filters</div>
              </div>
            ) : (
              <div className={viewMode === 'grid' 
                ? "grid grid-cols-1 md:grid-cols-2 gap-6" 
                : "space-y-4"
              }>
                {filteredAndSortedUsers.map((user) => (
                  <UserCard 
                    key={user.leetcode_id} 
                    user={user} 
                    viewMode={viewMode}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="xl:col-span-1 space-y-6">
            {/* Top Performers */}
            <div className="bg-black/20 backdrop-blur-md rounded-2xl p-6 border border-white/10">
              <div className="flex items-center mb-4">
                <Award className="h-5 w-5 text-yellow-400 mr-2" />
                <h2 className="text-xl font-bold text-white">Top Performers</h2>
              </div>
              <Leaderboard users={users} sortBy="total_solved" limit={5} />
            </div>

            {/* Quick Stats */}
            <div className="bg-black/20 backdrop-blur-md rounded-2xl p-6 border border-white/10">
              <h3 className="text-lg font-semibold text-white mb-4">Quick Stats</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-400">Active Users</span>
                  <span className="text-white font-semibold">{filteredAndSortedUsers.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Avg Problems</span>
                  <span className="text-white font-semibold">
                    {Math.round(
                      filteredAndSortedUsers.reduce((sum, user) => 
                        sum + (user.data?.difficulty_analysis?.total_solved || 0), 0
                      ) / filteredAndSortedUsers.length
                    )}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Experts</span>
                  <span className="text-purple-400 font-semibold">
                    {filteredAndSortedUsers.filter(u => 
                      u.data?.difficulty_analysis?.skill_level === 'Expert'
                    ).length}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
