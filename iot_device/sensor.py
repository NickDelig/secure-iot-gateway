
import os
import random
import time

import httpx


DEVICE_ID = "sensor_001"

GATEWAY_URL = os.getenv(
    "GATEWAY_URL",
    "https://gateway:8000/forward"
)

DEVICE_TOKEN = os.getenv("DEVICE_TOKEN")

CA_CERT_PATH = os.getenv(
    "CA_CERT_PATH",
    "/run/tls/ca.crt"
)

DEVICE_TOKEN = os.getenv("DEVICE_TOKEN")

if not DEVICE_TOKEN:
    raise RuntimeError(
        "DEVICE_TOKEN environment variable is required"
    )


def read_temperature():
    """Simulate a temperature sensor reading."""
    return round(random.uniform(20.0, 40.0), 2)


def send_to_gateway(data):
    """Send authenticated sensor data to the IoT Gateway."""

    headers = {
        "Authorization": f"Bearer {DEVICE_TOKEN}"
    }

    try:
        response = httpx.post(
            GATEWAY_URL,
            json=data,
            headers=headers,
            verify=CA_CERT_PATH,
            timeout=5.0
)

        response.raise_for_status()

        print("Gateway response:", response.json())

    except httpx.HTTPError as error:
        print("Communication error:", error)


def main():

    print(f"Starting IoT device: {DEVICE_ID}")

    while True:

        temperature = read_temperature()

        data = {
            "device_id": DEVICE_ID,
            "temperature": temperature,
            "sensor_type": "temperature"
        }

        print("\nSending measurement:", data)

        send_to_gateway(data)

        time.sleep(5)


if __name__ == "__main__":
    main()
