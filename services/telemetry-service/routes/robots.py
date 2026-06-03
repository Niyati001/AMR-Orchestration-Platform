from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Robot
from redis_client import get_all_robots
from schemas import RobotOut

router = APIRouter()


@router.get("/robots", response_model=list[RobotOut])
async def list_robots(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Robot))
    return result.scalars().all()


@router.get("/robots/{robot_id}", response_model=RobotOut)
async def get_robot(robot_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Robot).where(Robot.robot_id == robot_id))
    robot = result.scalar_one_or_none()
    if robot is None:
        raise HTTPException(status_code=404, detail="Robot not found")
    return robot


@router.get("/fleet/status")
async def fleet_status():
    robots = await get_all_robots()
    if not robots:
        return {"total": 0, "active": 0, "idle": 0, "charging": 0, "errors": 0, "avg_battery": 0}

    counts: dict[str, int] = {}
    for r in robots:
        s = r.get("status", "UNKNOWN")
        counts[s] = counts.get(s, 0) + 1

    avg_battery = sum(r.get("battery", 0) for r in robots) / len(robots)
    return {
        "total": len(robots),
        "active": counts.get("ACTIVE", 0),
        "idle": counts.get("IDLE", 0),
        "charging": counts.get("CHARGING", 0),
        "errors": counts.get("ERROR", 0) + counts.get("BLOCKED", 0),
        "avg_battery": round(avg_battery, 2),
    }
