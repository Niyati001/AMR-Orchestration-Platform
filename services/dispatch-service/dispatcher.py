import asyncio
import json
import logging
import math
from datetime import datetime, timezone

from redis_client import get_redis
from topsis import Candidate, run_topsis

logger = logging.getLogger("dispatcher")

_GROUP = "dispatch_cg"
_CONSUMER = "dispatcher_1"
_TASK_STREAM = "task_stream"
_DISPATCH_STREAM = "dispatch_stream"


def _euclidean(ax: float, ay: float, bx: float, by: float) -> float:
    return math.sqrt((ax - bx) ** 2 + (ay - by) ** 2)


async def _congestion_at(x: float, y: float, robots: list[dict], radius: float = 10.0) -> float:
    nearby = sum(
        1
        for r in robots
        if _euclidean(x, y, r.get("location", [0, 0])[0], r.get("location", [0, 0])[1]) < radius
    )
    return min(1.0, nearby / max(len(robots) * 0.2, 1))


async def dispatch_task(task: dict, r) -> dict | None:
    raw = await r.hgetall("robots:latest")
    all_robots: list[dict] = [json.loads(v) for v in raw.values()]

    eligible = [
        rb for rb in all_robots
        if rb.get("status") in ("IDLE", "ACTIVE") and rb.get("battery", 0) > 20
    ]

    if not eligible:
        logger.warning("No eligible robots for task %s", task.get("task_id"))
        return None

    candidates: list[Candidate] = []
    for rb in eligible:
        rx, ry = rb.get("location", [0, 0])
        px, py = task.get("pickup_x", 0), task.get("pickup_y", 0)
        dist = _euclidean(rx, ry, px, py)
        cong = await _congestion_at(rx, ry, all_robots)
        workload = 1.0 if rb.get("status") == "ACTIVE" else 0.0
        speed = max(rb.get("speed", 1.0), 0.1)
        delay = dist / speed
        candidates.append(
            Candidate(
                robot_id=rb["robot_id"],
                battery=rb.get("battery", 50.0),
                distance=dist,
                congestion=cong,
                workload=workload,
                estimated_delay=delay,
                health_score=rb.get("health_score", 1.0),
                priority_compat=min(1.0, rb.get("health_score", 1.0)),
            )
        )

    ranking = run_topsis(candidates)
    if not ranking:
        return None

    chosen_id, score = ranking[0]
    decision = {
        "task_id": task.get("task_id"),
        "chosen_robot": chosen_id,
        "topsis_score": round(score, 6),
        "ranking": [{"robot_id": rid, "score": round(s, 6)} for rid, s in ranking],
        "rejection_reasons": {
            rid: "lower TOPSIS score" for rid, _ in ranking[1:]
        },
        "decided_at": datetime.now(timezone.utc).isoformat(),
    }

    await r.xadd(_DISPATCH_STREAM, {"data": json.dumps(decision)}, maxlen=5_000)
    logger.info(
        "Dispatched task=%s -> robot=%s (score=%.4f)",
        task.get("task_id"),
        chosen_id,
        score,
    )
    return decision


async def consume_tasks():
    r = await get_redis()
    try:
        await r.xgroup_create(_TASK_STREAM, _GROUP, id="0", mkstream=True)
    except Exception:
        pass  # group already exists

    logger.info("Dispatch engine ready — consuming %s", _TASK_STREAM)
    while True:
        try:
            messages = await r.xreadgroup(
                _GROUP, _CONSUMER, {_TASK_STREAM: ">"}, count=10, block=1_000
            )
            for _, msgs in messages:
                for msg_id, fields in msgs:
                    try:
                        task = json.loads(fields["data"])
                        await dispatch_task(task, r)
                    except Exception as exc:
                        logger.error("Failed to process task %s: %s", msg_id, exc)
                    finally:
                        await r.xack(_TASK_STREAM, _GROUP, msg_id)
        except Exception as exc:
            logger.error("Dispatch loop error: %s", exc)
            await asyncio.sleep(1)
