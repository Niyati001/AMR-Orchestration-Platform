import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
logger = logging.getLogger("ws-gateway")

_clients: set[WebSocket] = set()


async def _broadcast(data: dict):
    if not _clients:
        return
    msg = json.dumps(data)
    dead: set[WebSocket] = set()
    for ws in list(_clients):
        try:
            await ws.send_text(msg)
        except Exception:
            dead.add(ws)
    _clients.difference_update(dead)


async def _redis_listener():
    r = await aioredis.from_url(REDIS_URL, decode_responses=True)
    streams = {
        "telemetry_stream": "$",
        "alert_stream": "$",
        "dispatch_stream": "$",
    }
    logger.info("WebSocket gateway listening to Redis streams")
    while True:
        try:
            events = await r.xread(streams, count=100, block=500)
            for stream_name, messages in events:
                for msg_id, fields in messages:
                    streams[stream_name] = msg_id
                    try:
                        data = json.loads(fields["data"])
                        data["_stream"] = stream_name
                        await _broadcast(data)
                    except Exception as exc:
                        logger.warning("Malformed stream message: %s", exc)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.error("Redis listener error: %s", exc)
            await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    listener = asyncio.create_task(_redis_listener())
    yield
    listener.cancel()
    try:
        await listener
    except asyncio.CancelledError:
        pass


app = FastAPI(title="AMR WebSocket Gateway", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    _clients.add(websocket)
    logger.info("Client connected. Total: %d", len(_clients))
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        _clients.discard(websocket)
        logger.info("Client disconnected. Total: %d", len(_clients))


@app.get("/health")
async def health():
    return {"status": "ok", "service": "ws-gateway", "clients": len(_clients)}
