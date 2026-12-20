from enum import Enum

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Device Manager API", version="0.1.0")


class DeviceStatus(str, Enum):
    online = "online"
    offline = "offline"
    upgrading = "upgrading"


class DeviceIn(BaseModel):
    serial: str = Field(min_length=3, max_length=32)
    model: str = Field(min_length=1, max_length=50)
    firmware: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    status: DeviceStatus = DeviceStatus.offline


class DeviceUpdate(BaseModel):
    firmware: str | None = Field(default=None, pattern=r"^\d+\.\d+\.\d+$")
    status: DeviceStatus | None = None


class Device(DeviceIn):
    id: int


devices: dict[int, Device] = {}
next_id = 1


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/devices", response_model=list[Device])
def list_devices(status: DeviceStatus | None = None):
    result = list(devices.values())
    if status is not None:
        result = [d for d in result if d.status == status]
    return result


@app.get("/devices/{device_id}", response_model=Device)
def get_device(device_id: int):
    device = devices.get(device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@app.post("/devices", response_model=Device, status_code=status.HTTP_201_CREATED)
def create_device(data: DeviceIn):
    global next_id
    if any(d.serial == data.serial for d in devices.values()):
        raise HTTPException(status_code=409, detail="Serial already exists")
    device = Device(id=next_id, **data.model_dump())
    devices[next_id] = device
    next_id += 1
    return device


@app.patch("/devices/{device_id}", response_model=Device)
def update_device(device_id: int, data: DeviceUpdate):
    device = devices.get(device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")
    changes = data.model_dump(exclude_unset=True)
    updated = device.model_copy(update=changes)
    devices[device_id] = updated
    return updated


@app.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: int):
    if devices.pop(device_id, None) is None:
        raise HTTPException(status_code=404, detail="Device not found")