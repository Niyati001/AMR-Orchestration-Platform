import asyncio
import random
import logging

import aiohttp

from config import (
    TELEMETRY_URL,
    NUM_ROBOTS,
    WAREHOUSE_WIDTH,
    WAREHOUSE_HEIGHT,
    TELEMETRY_INTERVAL_MIN,
    TELEMETRY_INTERVAL_MAX,
)
from robot import Robot

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("simulator")


async def run_robot(session: aiohttp.ClientSession, robot: Robot):
    while True:
        robot.update()
        payload = robot.to_telemetry()
        try:
            async with session.post(
                f"{TELEMETRY_URL}/telemetry",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=5),
            ) as resp:
                if resp.status != 200:
                    logger.warning(
                        "Telemetry rejected for %s: HTTP %s",
                        robot.robot_id,
                        resp.status,
                    )
        except Exception as exc:
            logger.debug("Send error for %s: %s", robot.robot_id, exc)

        await asyncio.sleep(random.uniform(TELEMETRY_INTERVAL_MIN, TELEMETRY_INTERVAL_MAX))


async def wait_for_service(url: str, retries: int = 30):
    async with aiohttp.ClientSession() as session:
        for attempt in range(retries):
            try:
                async with session.get(f"{url}/health", timeout=aiohttp.ClientTimeout(total=3)) as resp:
                    if resp.status == 200:
                        logger.info("Telemetry service ready at %s", url)
                        return
            except Exception:
                pass
            logger.info("Waiting for telemetry service... (%d/%d)", attempt + 1, retries)
            await asyncio.sleep(2)
    raise RuntimeError(f"Telemetry service not reachable at {url}")


async def main():
    await wait_for_service(TELEMETRY_URL)

    robots = [
        Robot(f"R{i + 1:02d}", WAREHOUSE_WIDTH, WAREHOUSE_HEIGHT)
        for i in range(NUM_ROBOTS)
    ]
    logger.info("Spawning %d robots -> %s", NUM_ROBOTS, TELEMETRY_URL)

    connector = aiohttp.TCPConnector(limit=NUM_ROBOTS * 2)
    async with aiohttp.ClientSession(connector=connector) as session:
        await asyncio.gather(*(run_robot(session, robot) for robot in robots))


if __name__ == "__main__":
    asyncio.run(main())
