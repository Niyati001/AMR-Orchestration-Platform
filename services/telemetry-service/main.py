from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from routes.robots import router as robots_router
from routes.telemetry import router as telemetry_router
from ws.fleet import stream_fleet_events


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="AMR Telemetry Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(telemetry_router)
app.include_router(robots_router)


@app.websocket("/fleet/live")
async def fleet_live(websocket: WebSocket):
    await stream_fleet_events(websocket)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "telemetry"}
