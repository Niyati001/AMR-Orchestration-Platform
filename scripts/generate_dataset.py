"""Generate a large synthetic telemetry dataset (JSONL) for offline analytics."""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

WAREHOUSE_W = 100
WAREHOUSE_H = 60
NUM_ROBOTS = 20
TARGET_EVENTS = 100_000
TICK_SECONDS = 1.5
OUTPUT = Path(__file__).parent.parent / "datasets" / "telemetry_100k.jsonl"


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def generate():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    states = {
        f"R{i+1:02d}": {
            "battery": random.uniform(60, 100),
            "location": [random.uniform(0, WAREHOUSE_W), random.uniform(0, WAREHOUSE_H)],
            "status": "IDLE",
            "health": random.uniform(0.85, 1.0),
            "temp": random.uniform(35, 45),
            "task_id": None,
        }
        for i in range(NUM_ROBOTS)
    }

    base = datetime.now(timezone.utc) - timedelta(hours=24)
    ticks = TARGET_EVENTS // NUM_ROBOTS
    count = 0

    with open(OUTPUT, "w") as fh:
        for tick in range(ticks):
            ts = (base + timedelta(seconds=tick * TICK_SECONDS)).isoformat()
            for robot_id, s in states.items():
                # Battery
                if s["status"] == "CHARGING":
                    s["battery"] = min(100, s["battery"] + random.uniform(0.4, 1.2))
                else:
                    s["battery"] = max(0, s["battery"] - random.uniform(0.03, 0.12))

                # State transitions
                if s["battery"] < 15 and s["status"] != "CHARGING":
                    s["status"] = "CHARGING"
                    s["task_id"] = None
                elif s["battery"] >= 95 and s["status"] == "CHARGING":
                    s["status"] = "IDLE"
                elif s["status"] == "IDLE" and random.random() < 0.05:
                    s["status"] = "ACTIVE"
                    s["task_id"] = f"T{random.randint(100,999)}"
                elif s["status"] == "ACTIVE" and random.random() < 0.02:
                    s["status"] = "IDLE"
                    s["task_id"] = None
                elif s["status"] == "ACTIVE" and random.random() < 0.002:
                    s["status"] = "ERROR"
                    s["task_id"] = None
                elif s["status"] == "ERROR" and random.random() < 0.05:
                    s["status"] = "IDLE"

                # Movement
                s["location"][0] = clamp(s["location"][0] + random.uniform(-2, 2), 0, WAREHOUSE_W)
                s["location"][1] = clamp(s["location"][1] + random.uniform(-2, 2), 0, WAREHOUSE_H)

                # Temperature
                s["temp"] = clamp(s["temp"] + random.uniform(-0.3, 0.3), 28, 75)

                speed = round(random.uniform(0.5, 2.5), 2) if s["status"] == "ACTIVE" else 0.0

                fh.write(json.dumps({
                    "robot_id": robot_id,
                    "battery": round(s["battery"], 2),
                    "speed": speed,
                    "location": [round(s["location"][0], 2), round(s["location"][1], 2)],
                    "status": s["status"],
                    "task_id": s["task_id"],
                    "obstacle_detected": random.random() < 0.01,
                    "temperature": round(s["temp"], 2),
                    "health_score": round(s["health"], 3),
                    "timestamp": ts,
                }) + "\n")
                count += 1

    print(f"Generated {count:,} events -> {OUTPUT}")


if __name__ == "__main__":
    generate()
