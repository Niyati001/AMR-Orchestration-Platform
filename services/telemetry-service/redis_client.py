import json
import os

import redis.asyncio as aioredis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = await aioredis.from_url(REDIS_URL, decode_responses=True)
    return _redis


async def publish_telemetry(data: dict):
    r = await get_redis()
    await r.xadd("telemetry_stream", {"data": json.dumps(data)}, maxlen=10_000)
    await r.hset("robots:latest", data["robot_id"], json.dumps(data))


async def publish_alert(alert: dict):
    r = await get_redis()
    await r.xadd("alert_stream", {"data": json.dumps(alert)}, maxlen=2_000)


async def get_all_robots() -> list[dict]:
    r = await get_redis()
    raw = await r.hgetall("robots:latest")
    return [json.loads(v) for v in raw.values()]
