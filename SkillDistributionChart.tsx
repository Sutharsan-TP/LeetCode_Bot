'use client'

import { motion } from 'framer-motion'
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts'

interface SkillDistributionData {
  skill_level: string
  user_count: number
}

interface SkillDistributionChartProps {
  data: SkillDistributionData[]
}

const COLORS = {
  'Beginner': '#10b981',
  'Intermediate': '#f59e0b', 
  'Advanced': '#ef4444',
  'Expert': '#8b5cf6'
}

export function SkillDistributionChart({ data }: SkillDistributionChartProps) {
  const chartData = data.map(item => ({
    name: item.skill_level,
    value: item.user_count,
    color: COLORS[item.skill_level as keyof typeof COLORS]
  }))

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay: 0.3 }}
      className="bg-black/20 backdrop-blur-md border border-white/10 rounded-2xl p-6"
    >
      <h3 className="text-xl font-semibold text-white mb-6">Skill Level Distribution</h3>
      <div className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              outerRadius={100}
              innerRadius={40}
              paddingAngle={5}
              dataKey="value"
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(0, 0, 0, 0.8)',
                border: '1px solid rgba(255, 255, 255, 0.1)',
                borderRadius: '12px',
                color: 'white'
              }}
            />
            <Legend
              wrapperStyle={{ color: 'white' }}
              formatter={(value) => <span style={{ color: 'white' }}>{value}</span>}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  )
}
