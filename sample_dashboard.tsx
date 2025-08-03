// Sample Next.js Dashboard Page Component
'use client';

import { useState, useEffect } from 'react';
import { User, Summary, FilterOption, SortOption } from '@/types/leetcode';

// Mock component imports (you'll implement these)
import UserCard from '@/components/UserCard';
import Leaderboard from '@/components/Leaderboard';
import SummaryStats from '@/components/SummaryStats';
import SearchFilters from '@/components/SearchFilters';

export default function DashboardPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [skillFilter, setSkillFilter] = useState<FilterOption>('all');
  const [sortBy, setSortBy] = useState<SortOption>('total_solved');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      // Load all users data
      const usersResponse = await fetch('/data/all_users_data.json');
      const usersData = await usersResponse.json();
      setUsers(usersData);

      // Load summary statistics
      const summaryResponse = await fetch('/data/summary.json');
      const summaryData = await summaryResponse.json();
      setSummary(summaryData);
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Filter and sort users
  const filteredAndSortedUsers = users
    .filter(user => {
      // Filter by search term
      if (searchTerm && !user.display_name.toLowerCase().includes(searchTerm.toLowerCase()) && 
          !user.leetcode_id.toLowerCase().includes(searchTerm.toLowerCase())) {
        return false;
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
      switch (sortBy) {
        case 'name':
          return a.display_name.localeCompare(b.display_name);
        case 'total_solved':
          const aTotal = a.data?.difficulty_analysis?.total_solved || 0;
          const bTotal = b.data?.difficulty_analysis?.total_solved || 0;
          return bTotal - aTotal;
        case 'skill_level':
          const skillOrder = { Expert: 4, Advanced: 3, Intermediate: 2, Beginner: 1 };
          const aSkill = skillOrder[a.data?.difficulty_analysis?.skill_level || 'Beginner'];
          const bSkill = skillOrder[b.data?.difficulty_analysis?.skill_level || 'Beginner'];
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
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">Loading LeetCode Analytics...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* Header */}
      <header className="bg-gray-800 shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <h1 className="text-3xl font-bold">LeetCode Analytics Dashboard</h1>
          <p className="text-gray-300 mt-2">
            Comprehensive analytics for {users.length} developers
          </p>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Summary Stats */}
        {summary && (
          <div className="mb-8">
            <SummaryStats summary={summary} />
          </div>
        )}

        {/* Search and Filters */}
        <div className="mb-8">
          <SearchFilters
            searchTerm={searchTerm}
            onSearchChange={setSearchTerm}
            skillFilter={skillFilter}
            onSkillFilterChange={setSkillFilter}
            sortBy={sortBy}
            onSortChange={setSortBy}
          />
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* User Cards Grid */}
          <div className="lg:col-span-2">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {filteredAndSortedUsers.map((user) => (
                <UserCard key={user.leetcode_id} user={user} />
              ))}
            </div>
            
            {filteredAndSortedUsers.length === 0 && (
              <div className="text-center py-12">
                <div className="text-gray-400 text-lg">
                  No users found matching your criteria
                </div>
              </div>
            )}
          </div>

          {/* Leaderboard Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-gray-800 rounded-lg p-6 sticky top-8">
              <h2 className="text-xl font-bold mb-4">🏆 Top Performers</h2>
              <Leaderboard users={users} sortBy="total_solved" limit={10} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Example UserCard Component
function UserCard({ user }: { user: User }) {
  const profile = user.data?.full_profile;
  const analysis = user.data?.difficulty_analysis;
  const consistency = user.data?.consistency_stats;

  if (!analysis) return null;

  const skillColors = {
    Beginner: 'bg-green-500',
    Intermediate: 'bg-yellow-500',
    Advanced: 'bg-red-500',
    Expert: 'bg-purple-500'
  };

  return (
    <div className="bg-gray-800 rounded-lg p-6 hover:bg-gray-750 transition-colors">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-semibold">{user.display_name}</h3>
          <p className="text-gray-400 text-sm">@{user.leetcode_id}</p>
        </div>
        <div className="flex items-center space-x-2">
          <span className={`px-3 py-1 rounded-full text-xs font-medium text-white ${skillColors[analysis.skill_level]}`}>
            {analysis.skill_level}
          </span>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 mb-4">
        <div className="text-center">
          <div className="text-2xl font-bold text-green-400">{analysis.total_solved}</div>
          <div className="text-xs text-gray-400">Problems Solved</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-400">{analysis.overall_acceptance_rate.toFixed(1)}%</div>
          <div className="text-xs text-gray-400">Success Rate</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-purple-400">{consistency?.current_streak || 0}</div>
          <div className="text-xs text-gray-400">Current Streak</div>
        </div>
      </div>

      {/* Difficulty Distribution */}
      <div className="space-y-2 mb-4">
        <div className="flex justify-between items-center">
          <span className="text-sm text-green-400">Easy</span>
          <span className="text-sm">{analysis.difficulty_distribution.easy.solved}</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <div 
            className="bg-green-400 h-2 rounded-full" 
            style={{ width: `${analysis.difficulty_distribution.easy.completion}%` }}
          ></div>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-sm text-yellow-400">Medium</span>
          <span className="text-sm">{analysis.difficulty_distribution.medium.solved}</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <div 
            className="bg-yellow-400 h-2 rounded-full" 
            style={{ width: `${analysis.difficulty_distribution.medium.completion}%` }}
          ></div>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-sm text-red-400">Hard</span>
          <span className="text-sm">{analysis.difficulty_distribution.hard.solved}</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <div 
            className="bg-red-400 h-2 rounded-full" 
            style={{ width: `${analysis.difficulty_distribution.hard.completion}%` }}
          ></div>
        </div>
      </div>

      {/* Action Button */}
      <button 
        onClick={() => window.open(`/users/${user.leetcode_id}`, '_blank')}
        className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-md transition-colors"
      >
        View Details
      </button>
    </div>
  );
}
