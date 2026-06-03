import React from 'react'
import { Robot } from '../types/robot'

interface Props {
  robots: Robot[]
  dispatchCount: number
}

export function FleetStats({ robots, dispatchCount }: Props) {
  const total    = robots.length
  const active   = robots.filter((r) => r.status === 'ACTIVE').length
  const idle     = robots.filter((r) => r.status === 'IDLE').length
  const charging = robots.filter((r) => r.status === 'CHARGING').length
  const errors   = robots.filter((r) => r.status === 'ERROR' || r.status === 'BLOCKED').length
  const avgBat   = total ? robots.reduce((s, r) => s + r.battery, 0) / total : 0

  const cards = [
    { label: 'Robots',     value: total,                           color: 'text-white' },
    { label: 'Active',     value: active,                          color: 'text-green-400' },
    { label: 'Idle',       value: idle,                            color: 'text-blue-400' },
    { label: 'Charging',   value: charging,                        color: 'text-yellow-400' },
    { label: 'Alerts',     value: errors,                          color: errors > 0 ? 'text-red-400' : 'text-gray-400' },
    { label: 'Dispatched', value: dispatchCount,                   color: 'text-purple-400' },
    { label: 'Avg Battery',value: `${avgBat.toFixed(1)}%`,         color: avgBat > 40 ? 'text-green-400' : 'text-orange-400' },
  ]

  return (
    <div className="grid grid-cols-4 sm:grid-cols-7 gap-3">
      {cards.map(({ label, value, color }) => (
        <div key={label} className="bg-gray-800 rounded-lg p-3 border border-gray-700 text-center">
          <div className={`text-2xl font-bold ${color}`}>{value}</div>
          <div className="text-xs text-gray-400 mt-1">{label}</div>
        </div>
      ))}
    </div>
  )
}
