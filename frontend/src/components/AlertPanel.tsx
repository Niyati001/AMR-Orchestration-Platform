import React from 'react'
import { Alert } from '../types/robot'

const STYLES: Record<string, string> = {
  LOW_BATTERY:      'border-yellow-600 bg-yellow-950 text-yellow-200',
  HIGH_TEMPERATURE: 'border-orange-600 bg-orange-950 text-orange-200',
  ROBOT_ERROR:      'border-red-600 bg-red-950 text-red-200',
}

interface Props {
  alerts: Alert[]
}

export function AlertPanel({ alerts }: Props) {
  const recent = [...alerts].reverse().slice(0, 25)

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 p-4 h-full">
      <h2 className="text-base font-semibold text-white mb-3 flex items-center gap-2">
        Alerts
        {alerts.length > 0 && (
          <span className="bg-red-600 text-white text-xs px-2 py-0.5 rounded-full animate-pulse">
            {alerts.length}
          </span>
        )}
      </h2>
      <div className="overflow-y-auto max-h-72 space-y-1.5 pr-1">
        {recent.map((a, i) => (
          <div key={i} className={`border rounded-lg px-3 py-2 ${STYLES[a.type] ?? 'border-gray-600 bg-gray-900 text-gray-300'}`}>
            <div className="flex justify-between items-center">
              <span className="text-xs font-semibold">{a.type.replace(/_/g, ' ')}</span>
              <span className="text-xs opacity-60">{new Date(a.timestamp).toLocaleTimeString()}</span>
            </div>
            <div className="text-xs opacity-80 mt-0.5">
              {a.robot_id}
              {a.battery   != null && ` · ${a.battery.toFixed(1)}%`}
              {a.temperature != null && ` · ${a.temperature.toFixed(1)}°C`}
            </div>
          </div>
        ))}
        {alerts.length === 0 && (
          <p className="text-gray-500 text-sm text-center py-8">No active alerts</p>
        )}
      </div>
    </div>
  )
}
