import random
import math
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class RobotStatus(str, Enum):
    IDLE = "IDLE"
    ACTIVE = "ACTIVE"
    CHARGING = "CHARGING"
    ERROR = "ERROR"
    BLOCKED = "BLOCKED"


class Robot:
    def __init__(self, robot_id: str, warehouse_width: int, warehouse_height: int):
        self.robot_id = robot_id
        self.warehouse_width = warehouse_width
        self.warehouse_height = warehouse_height
        self.battery = random.uniform(60, 100)
        self.speed = random.uniform(0.5, 2.5)
        self.location = [
            random.uniform(0, warehouse_width),
            random.uniform(0, warehouse_height),
        ]
        self.status = RobotStatus.IDLE
        self.task_id: Optional[str] = None
        self.obstacle_detected = False
        self.temperature = random.uniform(35, 45)
        self.health_score = random.uniform(0.85, 1.0)
        self.target_location = self._random_location()
        self._failure_prob = 0.001
        self._error_recovery_prob = 0.05

    def _random_location(self) -> list:
        return [
            random.uniform(0, self.warehouse_width),
            random.uniform(0, self.warehouse_height),
        ]

    def _distance_to_target(self) -> float:
        dx = self.target_location[0] - self.location[0]
        dy = self.target_location[1] - self.location[1]
        return math.sqrt(dx**2 + dy**2)

    def _move_toward_target(self):
        dist = self._distance_to_target()
        if dist < 0.5:
            return
        dx = (self.target_location[0] - self.location[0]) / dist
        dy = (self.target_location[1] - self.location[1]) / dist
        step = min(self.speed * 0.5, dist)
        self.location[0] += dx * step + random.uniform(-0.1, 0.1)
        self.location[1] += dy * step + random.uniform(-0.1, 0.1)
        self.location[0] = max(0, min(self.warehouse_width, self.location[0]))
        self.location[1] = max(0, min(self.warehouse_height, self.location[1]))

    def update(self):
        # Battery dynamics
        if self.status == RobotStatus.ACTIVE:
            self.battery -= random.uniform(0.05, 0.15)
        elif self.status == RobotStatus.CHARGING:
            self.battery = min(100.0, self.battery + random.uniform(0.5, 1.5))
        elif self.status == RobotStatus.IDLE:
            self.battery -= random.uniform(0.01, 0.03)

        self.battery = max(0.0, self.battery)

        # Low battery triggers charging
        if self.battery <= 15 and self.status not in (RobotStatus.CHARGING, RobotStatus.ERROR):
            self.status = RobotStatus.CHARGING
            self.task_id = None
            self.target_location = self._random_location()

        # Charging complete
        if self.status == RobotStatus.CHARGING and self.battery >= 95:
            self.status = RobotStatus.IDLE

        # Temperature drift
        self.temperature += random.uniform(-0.5, 0.5)
        if self.status == RobotStatus.ACTIVE:
            self.temperature += random.uniform(0, 0.3)
        self.temperature = max(28.0, min(85.0, self.temperature))

        # Health degrades with high temperature
        if self.temperature > 65:
            self.health_score = max(0.0, self.health_score - 0.002)

        # Random failure
        if (
            random.random() < self._failure_prob
            and self.status == RobotStatus.ACTIVE
        ):
            self.status = RobotStatus.ERROR
            self.speed = 0.0

        # Error recovery
        if self.status == RobotStatus.ERROR and random.random() < self._error_recovery_prob:
            self.status = RobotStatus.IDLE
            self.speed = random.uniform(0.5, 2.5)
            self.health_score = max(0.5, self.health_score - 0.05)

        # Movement and obstacle detection
        if self.status in (RobotStatus.ACTIVE, RobotStatus.IDLE):
            self._move_toward_target()
            self.obstacle_detected = random.random() < 0.02
            if self.obstacle_detected:
                self.status = RobotStatus.BLOCKED
                self.speed = 0.0
        elif self.status == RobotStatus.BLOCKED:
            # Attempt to clear path after a tick
            if random.random() < 0.6:
                self.status = RobotStatus.ACTIVE
                self.speed = random.uniform(0.5, 2.5)
                self.obstacle_detected = False
        else:
            self.obstacle_detected = False

        # Idle robots pick up tasks spontaneously (simulator behaviour)
        if self.status == RobotStatus.IDLE and self.battery > 20:
            if random.random() < 0.08:
                self.status = RobotStatus.ACTIVE
                self.task_id = f"T{random.randint(100, 999)}"
                self.target_location = self._random_location()
                self.speed = random.uniform(0.8, 2.5)

        # Deliver task when close to target
        if self.status == RobotStatus.ACTIVE and self._distance_to_target() < 1.5:
            self.status = RobotStatus.IDLE
            self.task_id = None
            self.target_location = self._random_location()

    def to_telemetry(self) -> dict:
        return {
            "robot_id": self.robot_id,
            "battery": round(self.battery, 2),
            "speed": round(self.speed, 2),
            "location": [round(self.location[0], 2), round(self.location[1], 2)],
            "status": self.status.value,
            "task_id": self.task_id,
            "obstacle_detected": self.obstacle_detected,
            "temperature": round(self.temperature, 2),
            "health_score": round(self.health_score, 3),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
