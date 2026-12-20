import pytest
from fastapi.testclient import TestClient

from server import main
from server.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    main.devices.clear()
    main.next_id = 1


def make_device(serial="SN-1"):
    return client.post("/devices", json={"serial": serial, "model": "AX3000", "firmware": "1.0.0"})


def test_create_device_returns_201():
    response = make_device()
    assert response.status_code == 201
    assert response.json()["id"] == 1


def test_get_missing_device_returns_404():
    assert client.get("/devices/42").status_code == 404


def test_invalid_firmware_returns_422():
    response = client.post("/devices", json={"serial": "SN-1", "model": "X", "firmware": "abc"})
    assert response.status_code == 422


def test_duplicate_serial_returns_409():
    make_device()
    assert make_device().status_code == 409


def test_patch_changes_only_given_fields():
    make_device()
    response = client.patch("/devices/1", json={"status": "online"})
    assert response.json()["status"] == "online"
    assert response.json()["firmware"] == "1.0.0"


def test_delete_device():
    make_device()
    assert client.delete("/devices/1").status_code == 204
    assert client.get("/devices/1").status_code == 404


def test_firmware_with_prefix_returns_422():
    response = client.post("/devices", json={"serial": "SN-1", "model": "X", "firmware": "beta-1.0.0"})
    assert response.status_code == 422


def test_filter_by_status():
    make_device("SN-1")
    make_device("SN-2")
    client.patch("/devices/1", json={"status": "online"})
    response = client.get("/devices", params={"status": "online"})
    assert [d["id"] for d in response.json()] == [1]