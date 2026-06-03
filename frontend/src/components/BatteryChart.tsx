import React from 'react'
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { Robot } from '../types/robot'

const PALETTE = ['#3b82f6', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4']

export interface BatteryPoint {
  time: string
  [key: string]: string | number
}

interface Props {
  history: BatteryPoint[]
  robots: Robot[]
}

export function BatteryChart({ history, robots }: Props) {
  const tracked = [...robots]
    .sort((a, b) => a.robot_id.localeCompare(b.robot_id))
    .slice(0, 6)

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 p-4">
      <h2 className="text-base font-semibold text-white mb-3">Battery Trends (last 30 snapshots)</h2>
      <ResponsiveContainer width="100%" height={200}>
        <LineChart data={history.slice(-30)}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
          <XAxis dataKey="time" tick={{ fill: '#6b7280', fontSize: 10 }} />
          <YAxis domain={[0, 100]} tick={{ fill: '#6b7280', fontSize: 10 }} unit="%" />
          <Tooltip
            contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: 8 }}
            labelStyle={{ color: '#9ca3af' }}
            itemStyle={{ color: '#e5e7eb' }}
          />
          <Legend wrapperStyle={{ color: '#9ca3af', fontSize: 11 }} />
          {tracked.map((r, i) => (
            <Line
              key={r.robot_id}
              type="monotone"
              dataKey={r.robot_id}
              stroke={PALETTE[i % PALETTE.length]}
              dot={false}
              strokeWidth={2}
              connectNulls
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
