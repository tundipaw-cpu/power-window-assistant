import os
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from database import get_connection, create_tables
from devices import router as devices_router
from rule_engine import (
    evaluate_device,
    evaluate_planned_outage_plan,
    evaluate_unexpected_outage_plan,
)

# Build the recovery plan after electricity returns.
from rule_engine import evaluate_power_restored_plan

app = FastAPI()
create_tables()
app.include_router(devices_router)

deployment_origins = os.getenv("CORS_ORIGINS", "")

allowed_origins = ["http://localhost:5173"]

allowed_origins.extend(
    origin.strip().rstrip("/")
    for origin in deployment_origins.split(",")
    if origin.strip
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/database-check")
def database_check():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT 1")
    result = cursor.fetchone()

    connection.close()

    return {"database": "ok", "result": result[0]}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/tables")
def list_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")

    tables = cursor.fetchall()
    connection.close()

    return {"tables": tables}


@app.get("/evaluate-device/{device_id}")
def evaluate_device_by_id(device_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        SELECT
            id,
            name,
            device_type,
            state,
            priority,
            charge_percent,
            capacity,
            cycle_duration,
            power_or_btu,
            output_power
        FROM devices
        WHERE id = ?
        """,
        (device_id,),
    )

    row = cursor.fetchone()
    connection.close()

    if row is None:
        return {"error": "device not found"}

    device = {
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

    return evaluate_device(device)


def get_readiness_summary(action_count, unknown_count):
    if action_count > 0:
        return ("Actions requiered", f"{action_count} actions need attention")
    if unknown_count > 0:
        device_word = "device" if unknown_count == 1 else "devices"
        verb = "needs" if unknown_count == 1 else "need"
        return (
            "Evaluation incomplete",
            f"{unknown_count} {device_word} {verb} further evaluation",
        )
    return ("System ready / No urgent action", "All evaluated devices are ready")


def get_all_devices():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            device_type,
            state,
            priority,
            charge_percent,
            capacity,
            cycle_duration,
            power_or_btu,
            output_power
        FROM devices
    """)
    rows = cursor.fetchall()
    connection.close()
    devices = []
    for row in rows:
        device = {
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
        devices.append(device)
    return devices


@app.get("/evaluate-all")
def evaluate_all_devices():
    devices = get_all_devices()
    results = []
    for device in devices:
        result = evaluate_device(device)
        results.append(result)

    results.sort(
        key=lambda item: (
            item["recommendation"] != "No urgent action",
            item["urgency_score"],
        ),
        reverse=True,
    )

    readiness_list = [
        item.copy() for item in results if item["recommendation"] != "No urgent action"
    ]

    for number, item in enumerate(readiness_list, start=1):
        item["step"] = number

    unknown_count = sum(1 for item in results if item["evaluation_status"] == "unknown")

    charge_count = sum(1 for item in readiness_list if item["action_type"] == "charge")
    check_count = sum(1 for item in readiness_list if item["action_type"] == "check")

    readiness_status, readiness_message = get_readiness_summary(
        len(readiness_list), unknown_count
    )
    return {
        "device_count": len(devices),
        "readiness_status": readiness_status,
        "readiness_message": readiness_message,
        "action_count": len(readiness_list),
        "results": results,
        "readiness_list": readiness_list,
        "unknown_count": unknown_count,
        "charge_count": charge_count,
        "check_count": check_count,
    }


@app.get("/evaluate-planned-outage")
def evaluate_planned_outage_devices(
    time_until_outage_minutes: int = Query(default=120, ge=0)
):
    devices = get_all_devices()
    plan = evaluate_planned_outage_plan(devices, time_until_outage_minutes)
    return plan


@app.get("/evaluate-unexpected-outage")
def evaluate_unexpected_outage_endpoint():
    devices = get_all_devices()
    emergency_plan = evaluate_unexpected_outage_plan(devices)
    return emergency_plan


@app.get("/evaluate-power-restored")
def evaluate_power_restored_endpoint():
    # Load the current devices from the shared SQLite database.
    devices = get_all_devices()

    # Build the recovery checklist using Power Restored rules.
    recovery_plan = evaluate_power_restored_plan(devices)

    # Return the recovery plan without modifying device records.
    return recovery_plan
