import pytest
import requests

from client.api_client import ApiError, DeviceApiClient


class FakeResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self._data = data
        self.ok = status_code < 400
        self.text = str(data)

    def json(self):
        return self._data


def test_404_raises_api_error(monkeypatch):
    client = DeviceApiClient("http://test")
    monkeypatch.setattr(client.session, "request",
                        lambda *a, **kw: FakeResponse(404, {"detail": "Device not found"}))
    with pytest.raises(ApiError) as exc:
        client.get_device(1)
    assert exc.value.status_code == 404


def test_connection_error_becomes_api_error(monkeypatch):
    client = DeviceApiClient("http://test")

    def boom(*a, **kw):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(client.session, "request", boom)
    with pytest.raises(ApiError):
        client.health()