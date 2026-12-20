import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

log = logging.getLogger(__name__)


class ApiError(Exception):
    def __init__(self, status_code, message):
        super().__init__(f"{status_code}: {message}")
        self.status_code = status_code
        self.message = message


class DeviceApiClient:
    def __init__(self, base_url, timeout=5.0, retries=3):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

        retry = Retry(
            total=retries,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "PUT", "DELETE"],
            respect_retry_after_header=True,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def _request(self, method, path, **kwargs):
        url = f"{self.base_url}{path}"
        log.debug("%s %s", method, url)
        try:
            response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        except requests.exceptions.RetryError as e:
            raise ApiError(0, f"gave up after retries: {e}") from e
        except requests.exceptions.ConnectionError as e:
            raise ApiError(0, f"cannot connect to {url}") from e
        except requests.exceptions.Timeout as e:
            raise ApiError(0, f"timeout after {self.timeout}s") from e

        log.info("%s %s -> %s", method, path, response.status_code)
        if not response.ok:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text
            raise ApiError(response.status_code, detail)
        if response.status_code == 204:
            return None
        return response.json()

    def health(self):
        return self._request("GET", "/health")

    def list_devices(self, status=None):
        params = {"status": status} if status else None
        return self._request("GET", "/devices", params=params)

    def get_device(self, device_id):
        return self._request("GET", f"/devices/{device_id}")

    def create_device(self, serial, model, firmware, status="offline"):
        body = {"serial": serial, "model": model, "firmware": firmware, "status": status}
        return self._request("POST", "/devices", json=body)

    def update_device(self, device_id, **changes):
        return self._request("PATCH", f"/devices/{device_id}", json=changes)

    def delete_device(self, device_id):
        return self._request("DELETE", f"/devices/{device_id}")