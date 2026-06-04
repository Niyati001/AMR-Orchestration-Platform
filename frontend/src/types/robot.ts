export type RobotStatus = 'IDLE' | 'ACTIVE' | 'CHARGING' | 'ERROR' | 'BLOCKED'

export interface Robot {
  robot_id: string
  battery: number
  speed: number
  location: [number, number]
  status: RobotStatus
  task_id: string | null
  obstacle_detected: boolean
  temperature: number
  health_score: number
  timestamp: string
}

export interface Alert {
  type: 'LOW_BATTERY' | 'HIGH_TEMPERATURE' | 'ROBOT_ERROR'
  robot_id: string
  battery?: number
  temperature?: number
  timestamp: string
}

export interface DispatchEvent {
  task_id: string
  chosen_robot: string
  topsis_score: number
  decided_at: string
}

export interface StreamEvent {
  _stream: string
  [key: string]: unknown
}
