import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

import redis.asyncio as aioredis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://amr_user:amr_password@localhost:5432/amr_platform",
)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="AMR Analytics Service", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


async def _get_robots() -> list[dict]:
    r = await aioredis.from_url(REDIS_URL, decode_responses=True)
    raw = await r.hgetall("robots:latest")
    await r.aclose()
    return [json.loads(v) for v in raw.values()]


@app.get("/analytics/fleet-summary")
async def fleet_summary():
    robots = await _get_robots()
    if not robots:
        return {"total": 0}

    statuses: dict[str, int] = {}
    for rb in robots:
        s = rb.get("status", "UNKNOWN")
        statuses[s] = statuses.get(s, 0) + 1

    avg_battery = sum(rb.get("battery", 0) for rb in robots) / len(robots)
    avg_health = sum(rb.get("health_score", 1.0) for rb in robots) / len(robots)
    return {
        "total": len(robots),
        "statuses": statuses,
        "avg_battery": round(avg_battery, 2),
        "avg_health": round(avg_health, 3),
    }


@app.get("/analytics/telemetry-rate")
async def telemetry_rate():
    since = datetime.now(timezone.utc) - timedelta(minutes=1)
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text("SELECT COUNT(*) FROM telemetry_logs WHERE timestamp >= :since"),
            {"since": since},
        )
        count = result.scalar() or 0
    return {"events_per_minute": count}


@app.get("/analytics/congestion")
async def congestion_map():
    robots = await _get_robots()
    grid: dict[str, int] = {}
    for rb in robots:
        loc = rb.get("location", [0, 0])
        cell_x = int(loc[0] // 10) * 10
        cell_y = int(loc[1] // 10) * 10
        key = f"{cell_x},{cell_y}"
        grid[key] = grid.get(key, 0) + 1
    hotspots = sorted(grid.items(), key=lambda kv: kv[1], reverse=True)[:10]
    return {"grid": grid, "hotspots": hotspots}


@app.get("/analytics/dispatch-stats")
async def dispatch_stats():
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text(
                "SELECT chosen_robot, COUNT(*) AS dispatches, AVG(topsis_score) AS avg_score "
                "FROM dispatch_decisions GROUP BY chosen_robot ORDER BY dispatches DESC LIMIT 20"
            )
        )
        rows = result.fetchall()
    return {
        "by_robot": [
            {"robot_id": row[0], "dispatches": row[1], "avg_topsis_score": round(row[2], 4)}
            for row in rows
        ]
    }


@app.get("/health")
async def health():
    return {"status": "ok", "service": "analytics"}
