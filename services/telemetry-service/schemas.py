from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TelemetryIn(BaseModel):
    robot_id: str
    battery: float = Field(ge=0, le=100)
    speed: float = Field(ge=0)
    location: list[float] = Field(min_length=2, max_length=2)
    status: str
    task_id: Optional[str] = None
    obstacle_detected: bool = False
    temperature: float
    health_score: float = Field(default=1.0, ge=0, le=1)
    timestamp: str


class RobotOut(BaseModel):
    robot_id: str
    battery: float
    status: str
    location_x: float
    location_y: float
    speed: float
    temperature: float
    health_score: float
    obstacle_detected: bool
    task_id: Optional[str]
    last_seen: datetime

    model_config = {"from_attributes": True}
