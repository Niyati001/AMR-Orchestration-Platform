import asyncio
import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from dispatcher import consume_tasks
from redis_client import get_redis

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(consume_tasks())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="AMR Dispatch Service", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.post("/tasks")
async def submit_task(task: dict):
    r = await get_redis()
    await r.xadd("task_stream", {"data": json.dumps(task)}, maxlen=10_000)
    return {"status": "queued", "task_id": task.get("task_id")}


@app.get("/health")
async def health():
    return {"status": "ok", "service": "dispatch"}
