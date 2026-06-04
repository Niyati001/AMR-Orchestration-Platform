"""Seed the dispatch service with synthetic tasks."""
import asyncio
import random
import uuid

import httpx

DISPATCH_URL = "http://localhost:8002"
WAREHOUSE_W = 100
WAREHOUSE_H = 60


async def seed(n: int = 500):
    async with httpx.AsyncClient(timeout=10) as client:
        for i in range(n):
            task = {
                "task_id": f"T{uuid.uuid4().hex[:6].upper()}",
                "priority": random.randint(1, 5),
                "pickup_x": round(random.uniform(0, WAREHOUSE_W), 1),
                "pickup_y": round(random.uniform(0, WAREHOUSE_H), 1),
                "dropoff_x": round(random.uniform(0, WAREHOUSE_W), 1),
                "dropoff_y": round(random.uniform(0, WAREHOUSE_H), 1),
            }
            resp = await client.post(f"{DISPATCH_URL}/tasks", json=task)
            print(f"[{i+1:03d}] {task['task_id']} priority={task['priority']} -> HTTP {resp.status_code}")
            await asyncio.sleep(0.2)


if __name__ == "__main__":
    asyncio.run(seed(300))
