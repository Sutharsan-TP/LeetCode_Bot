'use client'

import { motion } from 'framer-motion'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, ResponsiveContainer, Tooltip } from 'recharts'

interface TopLanguagesData {
  language: string
  total_problems: number
  user_count: number
}

interface TopLanguagesChartProps {
  data: TopLanguagesData[]
}

export function TopLanguagesChart({ data }: TopLanguagesChartProps) {
  const chartData = data.map(item => ({
    language: item.language,
    problems: item.total_problems,
    users: item.user_count
  }))

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay: 0.4 }}
      className="bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6"
    >
      <h3 className="text-xl font-semibold text-white mb-6">Top Programming Languages</h3>
      <div className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
            <XAxis 
              dataKey="language" 
              stroke="white"
              tick={{ fill: 'white', fontSize: 12 }}
            />
            <YAxis 
              stroke="white"
              tick={{ fill: 'white', fontSize: 12 }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(0, 0, 0, 0.8)',
                border: '1px solid rgba(255, 255, 255, 0.1)',
                borderRadius: '12px',
                color: 'white'
              }}
              formatter={(value, name) => [
                value,
                name === 'problems' ? 'Total Problems' : 'Users'
              ]}
            />
            <Bar 
              dataKey="problems" 
              fill="url(#gradient1)"
              radius={[4, 4, 0, 0]}
            />
            <defs>
              <linearGradient id="gradient1" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.8}/>
                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.8}/>
              </linearGradient>
            </defs>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  )
}
