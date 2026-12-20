import logging
import os
import time

from client.api_client import ApiError, DeviceApiClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("integration")

BASE_URL = os.getenv("API_URL", "http://localhost:8000")


def wait_for_server(client, attempts=10):
    for i in range(attempts):
        try:
            client.health()
            return
        except ApiError:
            log.warning("server not ready (%d/%d), waiting...", i + 1, attempts)
            time.sleep(1)
    raise SystemExit("server did not start")


def main():
    client = DeviceApiClient(BASE_URL)
    wait_for_server(client)

    for serial, model in [("SN-001", "AX3000"), ("SN-002", "AX3000"), ("SN-003", "BE9300")]:
        try:
            device = client.create_device(serial, model, "1.0.0", status="online")
            log.info("created device id=%s serial=%s", device["id"], device["serial"])
        except ApiError as e:
            if e.status_code == 409:
                log.warning("device %s already exists, skipping", serial)
            else:
                raise

    for device in client.list_devices(status="online"):
        if device["firmware"] != "1.1.0":
            client.update_device(device["id"], firmware="1.1.0")
            log.info("upgraded device id=%s to 1.1.0", device["id"])

    try:
        client.get_device(9999)
    except ApiError as e:
        log.error("expected error: %s", e)

    log.info("done, %d devices on server", len(client.list_devices()))


if __name__ == "__main__":
    main()