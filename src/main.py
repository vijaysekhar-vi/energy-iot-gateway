import argparse
import asyncio
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env", interpolate=False)

from src.aws_publisher import AWSPublisher


class SimulatedReader:
    def __init__(self):
        self.energy_kwh = 0.0
        self.previous_power = 0.0
        self.previous_time = time.monotonic()

    async def connect(self):
        print("Simulation mode started")
        self.previous_time = time.monotonic()

    async def read_telemetry(self):
        now = time.monotonic()
        self.energy_kwh += (
            self.previous_power * (now - self.previous_time) / 3_600_000
        )
        power = round(random.uniform(75, 95), 2)
        self.previous_power = power
        self.previous_time = now

        return {
            "device_id": os.environ["DEVICE_ID"],
            "site_id": os.environ["SITE_ID"],
            "manufacturer": "TP-Link",
            "model": "P116M",
            "equipment_type": "television",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "simulated",
            "plug_on": True,
            "power_watts": power,
            "energy_today_kwh": round(self.energy_kwh, 6),
            "energy_month_kwh": round(self.energy_kwh, 6),
            "voltage": None,
            "current_amps": None,
        }

    async def disconnect(self):
        pass


async def main(mode):
    if mode == "real":
        from src.tapo_reader import TapoReader
        reader = TapoReader()
    else:
        reader = SimulatedReader()

    interval = int(os.getenv("COLLECTION_INTERVAL", "30"))
    if interval <= 0:
        raise ValueError("COLLECTION_INTERVAL must be positive")

    publisher = AWSPublisher()
    connected = False

    try:
        await reader.connect()
        await asyncio.to_thread(publisher.connect)
        connected = True
        while True:
            telemetry = await reader.read_telemetry()
            await asyncio.to_thread(publisher.publish, telemetry)
            await asyncio.sleep(interval)
    finally:
        try:
            if connected:
                await asyncio.to_thread(publisher.disconnect)
        finally:
            await reader.disconnect()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["simulation", "real"],
                        default="simulation")
    args = parser.parse_args()

    try:
        asyncio.run(main(args.mode))
    except KeyboardInterrupt:
        print("Gateway stopped")
