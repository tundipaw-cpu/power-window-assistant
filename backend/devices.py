from fastapi import APIRouter
from database import get_connection
from typing import Optional
from pydantic import BaseModel
from device_profiles import DEVICE_PROFILES
from typing import Literal
from pydantic import Field
from fastapi import HTTPException

router = APIRouter()


class DeviceCreate(BaseModel):
    name: str
    device_type: str
    state: str
    priority: str
    charge_percent: Optional[int] = None
    capacity: Optional[int] = None
    cycle_duration: Optional[int] = None
    power_or_btu: Optional[int] = None
    output_power: Optional[int] = None


class DeviceUpdate(BaseModel):
    state: Optional[str] = None
    priority: Optional[Literal["Critical", "Important", "Optional"]] = None
    charge_percent: Optional[int] = Field(default=None, ge=0, le=100)


@router.get("/devices")
def get_devices():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, name, device_type, state, priority, charge_percent, capacity, cycle_duration, power_or_btu, output_power FROM devices"
    )
    rows = cursor.fetchall()
    connection.close()

    devices = []

    for row in rows:
        devices.append(
            {
                "id": row[0],
                "name": row[1],
                "device_type": row[2],
                "state": row[3],
                "priority": row[4],
                "charge_percent": row[5],
                "capacity": row[6],
                "cycle_duration": row[7],
                "power_or_btu": row[8],
                "output_power": row[9],
            }
        )

    return {"devices": devices}


@router.post("/devices")
def create_device(device: DeviceCreate):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO devices (
            name,
            device_type,
            state,
            priority,
            charge_percent,
            capacity,
            cycle_duration,
            power_or_btu,
            output_power
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            device.name,
            device.device_type,
            device.state,
            device.priority,
            device.charge_percent,
            device.capacity,
            device.cycle_duration,
            device.power_or_btu,
            device.output_power,
        ),
    )

    connection.commit()
    device_id = cursor.lastrowid
    connection.close()

    return {"status": "device added", "id": device_id}


@router.patch("/devices/{device_id}")
def update_device(device_id: int, updates: DeviceUpdate):
    # Include only fields actually supplied with non-null values.
    changes = updates.model_dump(exclude_unset=True, exclude_none=True)

    # Reject requests that contain no usable updates.
    if not changes:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    # Build an SQL UPDATE statement for the supplied fields.
    # Field names come only from the validated DeviceUpdate model.
    fields = ", ".join(f"{field} = ?" for field in changes)

    # Use SQL parameters for values to avoid SQL injection.
    values = list(changes.values())
    values.append(device_id)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Update the selected device without changing other fields.
        cursor.execute(f"UPDATE devices SET {fields} WHERE id = ?", values)

        # Report an error if the requested device does not exist.
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Device not found")

        # Save changes permanently to SQLite.
        connection.commit()

    finally:
        # Always close the connection.
        connection.close()

    return {
        "status": "device updated",
        "device_id": device_id,
        "updated_fields": changes,
    }


@router.delete("/devices/{device_id}")
def delete_device(device_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM devices WHERE id = ?", (device_id,))
    connection.commit()
    connection.close()

    return {"status": "device deleted", "id": device_id}


@router.get("/device-profiles")
def get_device_profiles():
    return {"profiles": DEVICE_PROFILES}
