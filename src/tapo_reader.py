import asyncio
import json
import os

from datetime import datetime, timezone
from pathlib import Path

from kasa import Discover, Module
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env", interpolate=False)


class TapoReader:

    def __init__(self):

        self.device = None

    async def connect(self):

        self.device = await Discover.discover_single(
            os.environ["TAPO_IP"],
            username=os.environ["TAPO_USERNAME"],
            password=os.environ["TAPO_PASSWORD"]
        )

        if self.device is None:
            raise ConnectionError("Tapo device not found")

        await self.device.update()

        if Module.Energy not in self.device.modules:
            raise RuntimeError("Energy monitoring is unavailable")

        print("Connected to:", self.device.alias)

        print(
            "Available features:",
            list(self.device.features)
        )

    def get_feature(self, name):

        feature = self.device.features.get(name)

        return feature.value if feature is not None else None

    async def read_telemetry(self):

        if self.device is None:
            raise RuntimeError("Tapo device is not connected")

        await self.device.update()

        power = self.get_feature("current_consumption")

        if power is None:
            raise RuntimeError("Power measurement is unavailable")

        return {
            "device_id": os.environ["DEVICE_ID"],

            "site_id": os.environ["SITE_ID"],

            "manufacturer": "TP-Link",

            "model": self.device.model,

            "equipment_type": "television",

            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "source": "actual",

            "plug_on": self.device.is_on,

            "power_watts": power,

            "energy_today_kwh":
                self.get_feature("consumption_today"),

            "energy_month_kwh":
                self.get_feature("consumption_this_month"),

            "voltage":
                self.get_feature("voltage"),

            "current_amps":
                self.get_feature("current")
        }

    async def disconnect(self):

        if self.device is not None:

            await self.device.disconnect()

            self.device = None


async def test():

    reader = TapoReader()

    try:

        await reader.connect()

        telemetry = await reader.read_telemetry()

        print(json.dumps(telemetry, indent=4))

    finally:

        await reader.disconnect()


if __name__ == "__main__":

    asyncio.run(test())