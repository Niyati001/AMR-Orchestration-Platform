import React from 'react'
import { Robot } from '../types/robot'

const STATUS_COLOR: Record<string, string> = {
  ACTIVE:   '#22c55e',
  IDLE:     '#3b82f6',
  CHARGING: '#f59e0b',
  ERROR:    '#ef4444',
  BLOCKED:  '#f97316',
}

const SVG_W = 700
const SVG_H = 420

interface Props {
  robots: Robot[]
  warehouseW: number
  warehouseH: number
}

export function WarehouseMap({ robots, warehouseW, warehouseH }: Props) {
  const sx = SVG_W / warehouseW
  const sy = SVG_H / warehouseH

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-700 p-4">
      <h2 className="text-base font-semibold text-white mb-3">Warehouse Floor</h2>

      <svg width="100%" viewBox={`0 0 ${SVG_W} ${SVG_H}`} className="rounded bg-gray-950">
        {/* grid lines */}
        {Array.from({ length: 11 }, (_, i) => (
          <line key={`v${i}`} x1={i * 70} y1={0} x2={i * 70} y2={SVG_H} stroke="#1f2937" strokeWidth={1} />
        ))}
        {Array.from({ length: 7 }, (_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 70} x2={SVG_W} y2={i * 70} stroke="#1f2937" strokeWidth={1} />
        ))}

        {robots.map((r) => {
          const cx = r.location[0] * sx
          const cy = r.location[1] * sy
          const fill = STATUS_COLOR[r.status] ?? '#6b7280'
          return (
            <g key={r.robot_id}>
              {r.status === 'ACTIVE' && (
                <circle cx={cx} cy={cy} r={8} fill="none" stroke={fill} strokeWidth={1.5} opacity={0}>
                  <animate attributeName="r"       from="8"  to="20" dur="1.5s" repeatCount="indefinite" />
                  <animate attributeName="opacity" from="0.6" to="0"  dur="1.5s" repeatCount="indefinite" />
                </circle>
              )}
              <circle cx={cx} cy={cy} r={7} fill={fill} opacity={0.92}>
                <title>{`${r.robot_id} | ${r.status} | Bat: ${r.battery.toFixed(1)}% | ${r.task_id ?? '—'}`}</title>
              </circle>
              <text x={cx + 9} y={cy + 4} fontSize={9} fill="#9ca3af">{r.robot_id}</text>
            </g>
          )
        })}
      </svg>

      <div className="flex flex-wrap gap-4 mt-3">
        {Object.entries(STATUS_COLOR).map(([status, color]) => (
          <div key={status} className="flex items-center gap-1.5">
            <div className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: color }} />
            <span className="text-xs text-gray-400">{status}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
