import React from 'react'
import { Robot } from '../types/robot'

const BADGE: Record<string, string> = {
  ACTIVE:   'bg-green-900 text-green-300',
  IDLE:     'bg-blue-900 text-blue-300',
  CHARGING: 'bg-yellow-900 text-yellow-300',
  ERROR:    'bg-red-900 text-red-300',
  BLOCKED:  'bg-orange-900 text-orange-300',
}

function BatteryBar({ level }: { level: number }) {
  const color = level > 50 ? 'bg-green-500' : level > 20 ? 'bg-yellow-500' : 'bg-red-500'
  return (
    <div className="w-full bg-gray-700 rounded-full h-1.5">
      <div className={`${color} h-1.5 rounded-full transition-all duration-300`} style={{ width: `${level}%` }} />
    </div>
  )
}

interface Props {
  robots: Robot[]
}

export function RobotList({ robots }: Props) {
  const sorted = [...robots].sort((a, b) => a.robot_id.localeCompare(b.robot_id))

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 p-4 h-full">
      <h2 className="text-base font-semibold text-white mb-3">Robot Fleet ({robots.length})</h2>
      <div className="overflow-y-auto max-h-72 space-y-1.5 pr-1">
        {sorted.map((r) => (
          <div key={r.robot_id} className="bg-gray-900 rounded-lg px-3 py-2 flex items-center gap-3">
            <span className="text-white font-mono font-bold text-sm w-10 shrink-0">{r.robot_id}</span>
            <span className={`text-xs px-2 py-0.5 rounded font-medium shrink-0 ${BADGE[r.status] ?? 'bg-gray-700 text-gray-300'}`}>
              {r.status}
            </span>
            <div className="flex-1 min-w-0">
              <div className="flex justify-between text-xs text-gray-400 mb-1">
                <span>{r.battery.toFixed(1)}%</span>
                <span>{r.temperature.toFixed(0)}°C</span>
              </div>
              <BatteryBar level={r.battery} />
            </div>
            <div className="text-xs text-gray-500 text-right w-24 shrink-0">
              <div className="text-gray-600">{r.location[0].toFixed(0)},{r.location[1].toFixed(0)}</div>
              {r.task_id && <div className="text-purple-400 truncate">{r.task_id}</div>}
            </div>
          </div>
        ))}
        {robots.length === 0 && (
          <p className="text-gray-500 text-sm text-center py-8">Waiting for robots...</p>
        )}
      </div>
    </div>
  )
}
