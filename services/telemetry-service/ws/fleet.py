import json

from fastapi import WebSocket, WebSocketDisconnect

from redis_client import get_redis


class ConnectionManager:
    def __init__(self):
        self._active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self._active.append(ws)

    def disconnect(self, ws: WebSocket):
        self._active = [c for c in self._active if c is not ws]

    async def broadcast(self, data: dict):
        msg = json.dumps(data)
        dead: list[WebSocket] = []
        for ws in list(self._active):
            try:
                await ws.send_text(msg)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)


manager = ConnectionManager()


async def stream_fleet_events(websocket: WebSocket):
    await manager.connect(websocket)
    r = await get_redis()
    stream_ids = {"telemetry_stream": "$", "alert_stream": "$"}
    try:
        while True:
            events = await r.xread(stream_ids, count=50, block=500)
            for stream_name, messages in events:
                for msg_id, fields in messages:
                    stream_ids[stream_name] = msg_id
                    data = json.loads(fields["data"])
                    data["_stream"] = stream_name
                    await manager.broadcast(data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)
