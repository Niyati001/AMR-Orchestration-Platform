import React, { useCallback, useRef, useState } from 'react'
import { AlertPanel } from './components/AlertPanel'
import { BatteryChart, BatteryPoint } from './components/BatteryChart'
import { DispatchLog } from './components/DispatchLog'
import { FleetStats } from './components/FleetStats'
import { RobotList } from './components/RobotList'
import { WarehouseMap } from './components/WarehouseMap'
import { useFleetWebSocket } from './hooks/useFleetWebSocket'
import { Alert, DispatchEvent, Robot, StreamEvent } from './types/robot'

const WAREHOUSE_W = 100
const WAREHOUSE_H = 60
const BATTERY_SNAPSHOT_INTERVAL_MS = 5_000

export default function App() {
  const [robots, setRobots] = useState<Map<string, Robot>>(new Map())
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [dispatches, setDispatches] = useState<DispatchEvent[]>([])
  const [batteryHistory, setBatteryHistory] = useState<BatteryPoint[]>([])

  const lastSnapshotTs = useRef(0)

  const handleMessage = useCallback((raw: unknown) => {
    const event = raw as StreamEvent

    if (event._stream === 'telemetry_stream') {
      const robot: Robot = {
        robot_id:          event.robot_id as string,
        battery:           event.battery as number,
        speed:             event.speed as number,
        location:          event.location as [number, number],
        status:            event.status as Robot['status'],
        task_id:           event.task_id as string | null,
        obstacle_detected: event.obstacle_detected as boolean,
        temperature:       event.temperature as number,
        health_score:      event.health_score as number,
        timestamp:         event.timestamp as string,
      }
      setRobots((prev) => new Map(prev).set(robot.robot_id, robot))

      const now = Date.now()
      if (now - lastSnapshotTs.current > BATTERY_SNAPSHOT_INTERVAL_MS) {
        lastSnapshotTs.current = now
        setRobots((current) => {
          const point: BatteryPoint = { time: new Date().toLocaleTimeString() }
          current.forEach((r, id) => { point[id] = Math.round(r.battery) })
          setBatteryHistory((h) => [...h.slice(-50), point])
          return current
        })
      }
    } else if (event._stream === 'alert_stream') {
      setAlerts((prev) => [...prev.slice(-199), event as unknown as Alert])
    } else if (event._stream === 'dispatch_stream') {
      setDispatches((prev) => [...prev.slice(-499), event as unknown as DispatchEvent])
    }
  }, [])

  useFleetWebSocket(handleMessage)

  const robotList = Array.from(robots.values())

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      <header className="bg-gray-900 border-b border-gray-800 px-6 py-3 sticky top-0 z-10">
        <div className="max-w-screen-2xl mx-auto flex items-center justify-between">
          <div>
            <h1 className="text-lg font-bold tracking-tight">AMR Fleet Orchestration Platform</h1>
            <p className="text-xs text-gray-500">TOPSIS · Redis Streams · Real-Time</p>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
            <span className="text-xs text-gray-400">Live</span>
            <span className="text-xs text-gray-600 ml-2">{robotList.length} robots</span>
          </div>
        </div>
      </header>

      <main className="max-w-screen-2xl mx-auto px-6 py-5 space-y-5">
        <FleetStats robots={robotList} dispatchCount={dispatches.length} />

        <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
          <div className="xl:col-span-2">
            <WarehouseMap robots={robotList} warehouseW={WAREHOUSE_W} warehouseH={WAREHOUSE_H} />
          </div>
          <AlertPanel alerts={alerts} />
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
          <BatteryChart history={batteryHistory} robots={robotList} />
          <RobotList robots={robotList} />
        </div>

        <DispatchLog events={dispatches} />
      </main>
    </div>
  )
}
