import { useCallback, useEffect, useRef } from 'react'

function resolveWsUrl(): string {
  if (import.meta.env.VITE_WS_URL) return import.meta.env.VITE_WS_URL as string
  const proto = window.location.protocol === 'https:' ? 'wss' : 'ws'
  return `${proto}://${window.location.host}/ws`
}

export function useFleetWebSocket(onMessage: (data: unknown) => void) {
  const ws = useRef<WebSocket | null>(null)
  const timer = useRef<ReturnType<typeof setTimeout>>()
  const onMessageRef = useRef(onMessage)
  onMessageRef.current = onMessage

  const connect = useCallback(() => {
    const url = resolveWsUrl()
    ws.current = new WebSocket(url)

    ws.current.onmessage = (evt) => {
      try {
        onMessageRef.current(JSON.parse(evt.data as string))
      } catch {
        // ignore malformed frames
      }
    }

    ws.current.onclose = () => {
      timer.current = setTimeout(connect, 2_000)
    }

    ws.current.onerror = () => {
      ws.current?.close()
    }
  }, [])

  useEffect(() => {
    connect()
    return () => {
      clearTimeout(timer.current)
      ws.current?.close()
    }
  }, [connect])
}
