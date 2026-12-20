import os
import random
import time

from datetime import datetime, timezone

from src.aws_publisher import AWSPublisher


def main():

    interval = int(os.getenv("COLLECTION_INTERVAL", "30"))

    if interval <= 0:
        raise ValueError("COLLECTION_INTERVAL must be positive")

    publisher = AWSPublisher()

    energy_kwh = 0.0

    publisher.connect()

    try:

        previous_time = time.monotonic()
        previous_power = 0.0

        while True:

            now = time.monotonic()

            energy_kwh += (
                previous_power *
                (now - previous_time) / 3_600_000
            )

            power = round(random.uniform(75, 95), 2)

            telemetry = {
                "device_id": os.getenv("DEVICE_ID", "TV001"),
                "site_id": os.getenv("SITE_ID", "HOME001"),
                "manufacturer": "TP-Link",
                "model": "P116M",
                "equipment_type": "television",

                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),

                "source": "simulated",
                "plug_on": True,

                "power_watts": power,

                "energy_today_kwh": round(energy_kwh, 6),

                "energy_month_kwh": round(energy_kwh, 6),

                "voltage": None,
                "current_amps": None
            }

            publisher.publish(telemetry)

            previous_time = now
            previous_power = power

            time.sleep(interval)

    except KeyboardInterrupt:

        print("Stopping publisher")

    finally:

        publisher.disconnect()


if __name__ == "__main__":

    main()