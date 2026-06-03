from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Robot(Base):
    __tablename__ = "robots"

    robot_id = Column(String, primary_key=True)
    battery = Column(Float, nullable=False)
    status = Column(String, nullable=False)
    location_x = Column(Float, nullable=False)
    location_y = Column(Float, nullable=False)
    speed = Column(Float, nullable=False, default=0.0)
    temperature = Column(Float, nullable=False, default=40.0)
    health_score = Column(Float, nullable=False, default=1.0)
    obstacle_detected = Column(Boolean, nullable=False, default=False)
    task_id = Column(String, nullable=True)
    last_seen = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )


class Task(Base):
    __tablename__ = "tasks"

    task_id = Column(String, primary_key=True)
    priority = Column(Integer, nullable=False, default=1)
    status = Column(String, nullable=False, default="PENDING")
    pickup_x = Column(Float, nullable=False)
    pickup_y = Column(Float, nullable=False)
    dropoff_x = Column(Float, nullable=False)
    dropoff_y = Column(Float, nullable=False)
    assigned_robot = Column(String, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )


class TelemetryLog(Base):
    __tablename__ = "telemetry_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    robot_id = Column(String, nullable=False, index=True)
    battery = Column(Float, nullable=False)
    status = Column(String, nullable=False)
    location_x = Column(Float, nullable=False)
    location_y = Column(Float, nullable=False)
    speed = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)
    health_score = Column(Float, nullable=False)
    obstacle_detected = Column(Boolean, nullable=False)
    task_id = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)


class DispatchDecision(Base):
    __tablename__ = "dispatch_decisions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String, nullable=False, index=True)
    chosen_robot = Column(String, nullable=False)
    topsis_score = Column(Float, nullable=False)
    decided_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
