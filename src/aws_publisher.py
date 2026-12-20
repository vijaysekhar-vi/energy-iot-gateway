import json
import os
from pathlib import Path

from awscrt import mqtt
from awsiot import mqtt_connection_builder
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

class AWSPublisher:

    def __init__(self):

        self.topic = os.environ["AWS_IOT_TOPIC"]

        self.connection = mqtt_connection_builder.mtls_from_path(
            endpoint=os.environ["AWS_IOT_ENDPOINT"],

            client_id=os.environ["AWS_IOT_CLIENT_ID"],

            cert_filepath=str(
                ROOT / os.environ["AWS_CERTIFICATE"]
            ),

            pri_key_filepath=str(
                ROOT / os.environ["AWS_PRIVATE_KEY"]
            ),

            ca_filepath=str(
                ROOT / os.environ["AWS_ROOT_CA"]
            ),

            port=int(os.getenv("AWS_IOT_PORT", "8883")),

            clean_session=True,

            keep_alive_secs=30
        )

    def connect(self):

        self.connection.connect().result(timeout=30)

        print("Connected to AWS IoT Core")

    def publish(self, telemetry):

        payload = json.dumps(telemetry)

        future, _ = self.connection.publish(
            topic=self.topic,
            payload=payload,
            qos=mqtt.QoS.AT_LEAST_ONCE
        )

        future.result(timeout=30)

        print("Published:", payload)

    def disconnect(self):

        self.connection.disconnect().result(timeout=10)

        print("Disconnected")