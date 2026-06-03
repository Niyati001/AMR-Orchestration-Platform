from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Robot, TelemetryLog
from redis_client import publish_alert, publish_telemetry
from schemas import TelemetryIn

router = APIRouter()


@router.post("/telemetry")
async def ingest_telemetry(payload: TelemetryIn, db: AsyncSession = Depends(get_db)):
    ts = datetime.now(timezone.utc)

    result = await db.execute(select(Robot).where(Robot.robot_id == payload.robot_id))
    robot = result.scalar_one_or_none()

    if robot is None:
        robot = Robot(robot_id=payload.robot_id)
        db.add(robot)

    robot.battery = payload.battery
    robot.status = payload.status
    robot.location_x = payload.location[0]
    robot.location_y = payload.location[1]
    robot.speed = payload.speed
    robot.temperature = payload.temperature
    robot.health_score = payload.health_score
    robot.obstacle_detected = payload.obstacle_detected
    robot.task_id = payload.task_id
    robot.last_seen = ts

    db.add(
        TelemetryLog(
            robot_id=payload.robot_id,
            battery=payload.battery,
            status=payload.status,
            location_x=payload.location[0],
            location_y=payload.location[1],
            speed=payload.speed,
            temperature=payload.temperature,
            health_score=payload.health_score,
            obstacle_detected=payload.obstacle_detected,
            task_id=payload.task_id,
            timestamp=ts,
        )
    )
    await db.commit()

    data = payload.model_dump()
    data["timestamp"] = ts.isoformat()
    await publish_telemetry(data)

    if payload.battery < 15:
        await publish_alert({
            "type": "LOW_BATTERY",
            "robot_id": payload.robot_id,
            "battery": payload.battery,
            "timestamp": ts.isoformat(),
        })
    if payload.temperature > 65:
        await publish_alert({
            "type": "HIGH_TEMPERATURE",
            "robot_id": payload.robot_id,
            "temperature": payload.temperature,
            "timestamp": ts.isoformat(),
        })
    if payload.status == "ERROR":
        await publish_alert({
            "type": "ROBOT_ERROR",
            "robot_id": payload.robot_id,
            "timestamp": ts.isoformat(),
        })

    return {"status": "ok"}
