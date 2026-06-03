import React from 'react'
import { DispatchEvent } from '../types/robot'

interface Props {
  events: DispatchEvent[]
}

export function DispatchLog({ events }: Props) {
  const recent = [...events].reverse().slice(0, 20)

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 p-4">
      <h2 className="text-base font-semibold text-white mb-3">
        TOPSIS Dispatch Log
        <span className="ml-2 text-xs text-gray-500">({events.length} total)</span>
      </h2>
      <div className="overflow-x-auto">
        <table className="w-full text-xs text-gray-300">
          <thead>
            <tr className="text-gray-500 border-b border-gray-700">
              <th className="text-left pb-2 pr-4">Task</th>
              <th className="text-left pb-2 pr-4">Robot</th>
              <th className="text-left pb-2 pr-4">Score</th>
              <th className="text-left pb-2">Time</th>
            </tr>
          </thead>
          <tbody>
            {recent.map((d, i) => (
              <tr key={i} className="border-b border-gray-700/50 hover:bg-gray-700/30">
                <td className="py-1.5 pr-4 font-mono text-purple-300">{d.task_id}</td>
                <td className="py-1.5 pr-4 font-mono text-green-300">{d.chosen_robot}</td>
                <td className="py-1.5 pr-4">{d.topsis_score.toFixed(4)}</td>
                <td className="py-1.5 text-gray-500">
                  {new Date(d.decided_at).toLocaleTimeString()}
                </td>
              </tr>
            ))}
            {events.length === 0 && (
              <tr>
                <td colSpan={4} className="py-8 text-center text-gray-600">No dispatches yet</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
