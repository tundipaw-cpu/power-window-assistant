def get_charge_status(device):
    charge = device.get("charge_percent")
    if charge is None:
        return "not_applicable"
    if charge < 30:
        return "low"
    if charge < 60:
        return "medium"
    return "good"


def get_priority_score(device):
    priority = device.get("priority")

    if priority == "Critical":
        return 3
    if priority == "Important":
        return 2
    if priority == "Optional":
        return 1
    return 0


def get_urgency_score(device):
    charge_status = get_charge_status(device)
    priority_score = get_priority_score(device)

    urgency_score = priority_score

    if charge_status == "low":
        urgency_score += 2
    elif charge_status == "medium":
        urgency_score += 1
    return urgency_score


def needs_charging(device):
    device_type = device.get("device_type")
    priority = device.get("priority")
    charge_status = get_charge_status(device)

    battery_devices = ["Phone", "Laptop", "Powerbank", "UPS/Backup Battery"]

    if device_type not in battery_devices:
        return False
    if charge_status == "not_applicable":
        return False

    if device_type in ["Powerbank", "UPS/Backup Battery"]:
        return charge_status in ["low", "medium"]
    if charge_status == "low":
        return True
    if charge_status == "medium" and priority in ["Critical", "Important"]:
        return True
    return False


def get_evaluation_status(device, recommendation):
    battery_devices = [
        "Phone",
        "Laptop",
        "Powerbank",
        "UPS/Backup Battery",
    ]

    device_type = device.get("device_type")

    # Devices without implemented rules
    if device_type not in battery_devices:
        return "unknown"

        # Refrigerators and freezers use operating-state rules
    # instead of battery charge rules.
    if device_type in ["Refrigerator", "Freezer"]:

        # Normalize the operating state for reliable comparison.
        state = (device.get("state") or "").strip().lower()

        # An explicitly switched-off cooling device requires
        # the user to verify its power state.
        if state == "off":
            return "action_required"

        # ON does not confirm actual cooling performance.
        # Missing or unknown states also remain unverified.
        return "unknown"

    if device_type == "Router/Modem":
        state = (device.get("state") or "").strip().lower()

        if state == "off":
            return "action_required"

        return "unknown"

    # Battery level is missing
    if device.get("charge_percent") is None:
        return "unknown"

    # Charging or another action is required
    if recommendation != "No urgent action":
        return "action_required"

    # Battery level was evaluated, no action required
    return "ready"


def evaluate_cooling_device(device):
    # Read the device type and operating state.
    device_type = device.get("device_type")
    state = (device.get("state") or "").strip().lower()

    # An empty or unknown state requires verification.
    if state in ["", "unknown"]:
        return "Check device operating state"

    # An offline device may have been switched off intentionally.
    # Ask the user to verify rather than automatically switch it on.
    if state == "off":
        return f"Check {device_type.lower()} power state"

    # Power being on does not guarantee proper cooling.
    if state == "on":
        return "No urgent action"

    # Older database entries may contain non-standard states.
    return "Check device operating state"


def evaluate_operating_state(device):
    device_type = device.get("device_type")
    state = (device.get("state") or "").strip().lower()

    if state in ["", "unknown"]:
        return f"Check {device_type.lower()} operating state"
    if state == "off":
        return f"Check {device_type.lower()} power state"
    if state == "on":
        return f"No urgent action"

    return f"Check {device_type.lower()} operating state"


def evaluate_generator(device):
    device_type = device.get("device_type")
    state = (device.get("state") or "").strip().lower()

    if state == "off":
        return f"Check generator fuel level and readiness"
    if state == "on":
        return f"Check generator fuel level and operation condition"

    return f"Check generator state and fuel level"


def evaluate_lighting(device):
    priority = device.get("priority")
    state = (device.get("state") or "").strip().lower()

    if state not in ["on", "off"]:
        return "Check lighting operating state"
    if priority == "Critical":
        return "Check emergency lighting availability"

    return "No urgent action"


def get_action_type(recommendation):
    if recommendation.startswith("Charge "):
        return "charge"
    if recommendation.startswith("Check "):
        return "check"
    if recommendation == ("No urgent action"):
        return "none"

    return "other"


def evaluate_power_available(device):
    urgency_score = get_urgency_score(device)
    recommendation = "No urgent action"
    if needs_charging(device):
        device_type = device["device_type"]

        if device_type == "Phone":
            recommendation = "Charge phone before outage"

        elif device_type == "Laptop":
            recommendation = "Charge laptop before outage"

        elif device_type == "Powerbank":
            recommendation = "Charge powerbank before outage"

        elif device_type == "UPS/Backup Battery":
            recommendation = "Charge UPS before outage"

        # Evaluate refrigerators and freezers using their operating state.

    battery_devices = ["Phone", "Laptop", "Powerbank", "UPS/Backup Battery"]

    if (
        device["device_type"] in battery_devices
        and device.get("charge_percent") is None
    ):
        recommendation = "Check battery level"

    if device["device_type"] in ["Refrigerator", "Freezer"]:
        recommendation = evaluate_cooling_device(device)
    if device["device_type"] in ["Router/Modem"]:
        recommendation = evaluate_operating_state(device)
    if device["device_type"] in ["Generator"]:
        recommendation = evaluate_generator(device)
    if device["device_type"] in ["Lighting"]:
        recommendation = evaluate_lighting(device)

    evaluation_status = get_evaluation_status(device, recommendation)
    action_type = get_action_type(recommendation)
    return {
        "device_id": device["id"],
        "mode": "power_available",
        "device_type": device["device_type"],
        "priority": device["priority"],
        "urgency_score": urgency_score,
        "recommendation": recommendation,
        "evaluation_status": evaluation_status,
        "action_type": action_type,
    }


def evaluate_unexpected_outage(device):
    device_type = device["device_type"]
    priority = device["priority"]
    charge = device.get("charge_percent")
    state = device.get("state", "Unknown")
    recommendation = "No immediate action"
    action_type = "none"
    urgency_score = 0
    battery_devices = ["Phone", "Laptop", "Powerbank", "UPS/Backup Battery"]
    if device_type in battery_devices:
        if charge is None:
            recommendation = "Check remaining battery level."
            action_type = "check"
            urgency_score = 3
        elif device_type in ["Phone", "Laptop"]:
            if state == "Off":
                recommendation = "Keep the device off to preserve battery."
                action_type = "none"
                urgency_score = 0
            elif charge < 30:
                recommendation = "Enable power saving and conserve battery."
                action_type = "conserve"
                urgency_score = 5
            elif charge < 60:
                recommendation = "Reduce unnecessary battery usage."
                action_type = "conserve"
                urgency_score = 3
        elif device_type in ["Powerbank", "UPS/Backup Battery"]:
            if charge < 30:
                # Protect limited backup energy for essential devices.
                recommendation = "Reserve remaining backup power for critical devices."
                action_type = "conserve"
                urgency_score = 5

            elif charge < 60:
                recommendation = "Avoid unnecessary backup power consumption."
                action_type = "conserve"
                urgency_score = 3
    elif device_type in ["Refrigerator", "Freezer"]:
        if state == "Unknown":
            recommendation = "Check the appliance status and keep the door closed."
            action_type = "check"
            urgency_score = 3
        else:
            recommendation = "Keep the door closed to preserve cooling."
            action_type = "conserve"
            urgency_score = 3
    elif device_type == "Router/Modem":
        recommendation = "Check whether the router has backup power."
        action_type = "check"
        urgency_score = 3
    elif device_type == "Generator":
        if state == "Unknown":
            recommendation = "Check generator status before considering backup power."
            action_type = "check"
            urgency_score = 3
        elif state == "Off":
            recommendation = (
                "Keep the generator off until backup power is needed "
                "and safe operation is confirmed."
            )
            action_type = "none"
            urgency_score = 0
        elif state == "On":
            recommendation = (
                "Operate a fuel-powered generator only outdoors "
                "well away from doors, windows, and vents."
            )
            action_type = "safety"
            urgency_score = 5
        else:
            recommendation = "Verify generator state before taking action."
            action_type = "check"
            urgency_score = 3
    elif device_type == "Lighting":
        recommendation = "Use available emergency lightning only as needed."
        action_type = "conserve"
        urgency_score = 2
    if priority == "Critical" and action_type != "none":
        urgency_score += 1
    return {
        "device_id": device["id"],
        "mode": "unexpected_outage",
        "device_type": device_type,
        "priority": priority,
        "urgency_score": urgency_score,
        "recommendation": recommendation,
        "evaluation_status": ("action_required" if action_type != "none" else "ready"),
        "action_type": action_type,
    }


def evaluate_power_restored(device):
    device_type = device["device_type"]
    priority = device["priority"]
    state = device.get("state", "Unknown")
    charge_status = get_charge_status(device)
    urgency_score = get_urgency_score(device)

    # Default result: no immediate recovery action.
    recommendation = "No immediate recovery action"
    action_type = "none"

    battery_devices = ["Phone", "Laptop", "Powerbank", "UPS/Backup Battery"]

    if device_type in battery_devices:
        if charge_status == "low":
            recommendation = "Recharge the device when safe power is available"
            action_type = "charge"

        elif charge_status == "medium":
            recommendation = "Schedule charging based on device priority"
            action_type = "charge"

        # Check that cooling appliances have resumed normal operation.
    elif device_type in ["Refrigerator", "Freezer"]:
        if state != "On":
            recommendation = "Check that cooling has resumed normally"
            action_type = "check"

        # Confirm that network equipment is operating again.
    elif device_type == "Router/Modem":
        if state != "On":
            recommendation = "Check router power and network connection"
            action_type = "check"

    # Generator transitions require special care.
    elif device_type == "Generator":
        # Treat missing or unknown states as unverified.
        if state in ["", "Unknown", None]:
            recommendation = "Verify generator state after power restoration"
            action_type = "check"

        elif state == "On":
            # Never assume that switching power sources is automatic or safe.
            recommendation = (
                "Confirm safe transfer to utility power "
                "using approved equipment and procedures"
            )
            action_type = "check"

        elif state == "Off":
            # A stopped generator does not require immediate action.
            recommendation = "No immediate recovery action"
            action_type = "none"

        else:
            # Unsupported states must be verified manually.
            recommendation = "Verify generator operating state"
            action_type = "check"

    # Only mark an evaluation as requiring action when needed.
    evaluation_status = "action_required" if action_type != "none" else "ready"

    return {
        "device_id": device["id"],
        "mode": "power_restored",
        "device_type": device_type,
        "priority": priority,
        "urgency_score": urgency_score if action_type != "none" else 0,
        "recommendation": recommendation,
        "evaluation_status": evaluation_status,
        "action_type": action_type,
    }


def evaluate_power_restored_plan(devices):
    # Evaluate all devices after electricity is restored.
    results = [evaluate_power_restored(device) for device in devices]

    # Include only devices that require recovery actions.
    recovery_actions = [result for result in results if result["action_type"] != "none"]

    # Prioritize the most urgent recovery actions.
    recovery_actions.sort(key=lambda item: item["urgency_score"], reverse=True)

    # Build a numbered recovery checklist.
    readiness_list = []

    for step, result in enumerate(recovery_actions, start=1):
        readiness_list.append(
            {
                "step": step,
                "device_id": result["device_id"],
                "priority": result["priority"],
                "urgency_score": result["urgency_score"],
                "recommendation": result["recommendation"],
                "action_type": result["action_type"],
            }
        )

    # Return the recovery plan and individual evaluations.
    return {
        "mode": "power_restored",
        "device_count": len(devices),
        "action_count": len(readiness_list),
        "readiness_message": (
            "Recovery actions required"
            if readiness_list
            else "No immediate recovery actions"
        ),
        "readiness_list": readiness_list,
        "results": results,
    }


def get_emergency_tips(devices):
    tips = [
        "Use battery-powered lighting instead of candles.",
        "Keep refrigerator and freezer doors closed.",
        "Conserve phone battery for essential communication.",
    ]
    has_generator = any(device["device_type"] == "Generator" for device in devices)
    if has_generator:
        tips.append(
            "Never operate a fuel-powered generator indoors, "
            "in a garage, or near doors, windows, and vents."
        )
    has_backup_power = any(
        device["device_type"] in ["Powerbank", "UPS/Backup Battery"]
        for device in devices
    )
    if has_backup_power:
        tips.append("Reserve available backup power for essential devices.")
    return tips


def evaluate_unexpected_outage_plan(devices):
    results = [evaluate_unexpected_outage(device) for device in devices]
    emergency_actions = [
        result
        for result in results
        if result["action_type"] != "none"
        and result["priority"] == "Critical"
        or result["priority"] == "Important"
        and result["urgency_score"] >= 5
    ]
    emergency_actions.sort(key=lambda item: item["urgency_score"], reverse=True)
    readiness_list = []
    for step, result in enumerate(emergency_actions, start=1):
        readiness_list.append(
            {
                "step": step,
                "device_id": result["device_id"],
                "priority": result["priority"],
                "urgency_score": result["urgency_score"],
                "recommendation": result["recommendation"],
                "action_type": result["action_type"],
            }
        )
    return {
        "mode": "unexpected_outage",
        "device_count": len(devices),
        "action_count": len(readiness_list),
        "readiness_message": (
            "Emergency actions required"
            if readiness_list
            else "No immediate emergency actions"
        ),
        "readiness_list": readiness_list,
        "emergency_tips": get_emergency_tips(devices),
        "results": results,
    }


def get_outage_time_status(time_until_outage_minutes):
    if (
        time_until_outage_minutes is None
        or isinstance(time_until_outage_minutes, bool)
        or not isinstance(time_until_outage_minutes, (int, float))
        or time_until_outage_minutes < 0
    ):
        return "unknown"
    if time_until_outage_minutes <= 30:
        return "urgent"
    if time_until_outage_minutes <= 120:
        return "limited"
    return "normal"


def get_safety_buffer_minutes(time_until_outage_minutes):
    if (
        time_until_outage_minutes is None
        or isinstance(time_until_outage_minutes, bool)
        or not isinstance(time_until_outage_minutes, (int, float))
        or time_until_outage_minutes < 0
    ):
        return 0
    buffer_minutes = min(time_until_outage_minutes * 0.10, 15)
    import math

    return math.ceil(buffer_minutes)


def get_planned_outage_advice(device, recommendation, time_status):
    battery_devices = ["Phone", "Laptop", "Powerbank", "UPS/Backup Battery"]
    if (
        device.get("device_type") not in battery_devices
        or get_action_type(recommendation) != "charge"
    ):
        return None
    if time_status == "urgent":
        return "Charge immediately if safe and power is available"
    if time_status == "limited":
        return "Prioritize charging before the outage"
    if time_status == "normal":
        return "Prepare the device before the scheduled outage"


def evaluate_planned_outage(device, time_until_outage_minutes=120):
    result = evaluate_power_available(device)
    result["mode"] = "planned_outage"
    result["time_until_outage_minutes"] = time_until_outage_minutes
    result["outage_time_status"] = get_outage_time_status(time_until_outage_minutes)
    safety_buffer = get_safety_buffer_minutes(time_until_outage_minutes)
    available_time = (
        max(0, time_until_outage_minutes - safety_buffer)
        if isinstance(time_until_outage_minutes, (int, float))
        and not isinstance(time_until_outage_minutes, bool)
        else None
    )
    result["safety_buffer_minutes"] = safety_buffer
    result["available_preparation_minutes"] = available_time
    result["outage_advice"] = get_planned_outage_advice(
        device, result["recommendation"], result["outage_time_status"]
    )
    return result


def get_parallel_task_candidates(readiness_list, available_preparation_minutes):
    if available_preparation_minutes is None or available_preparation_minutes <= 0:
        return []
    charging_tasks = [
        item for item in readiness_list if item["action_type"] == "charge"
    ]
    if len(charging_tasks) < 2:
        return []
    return [item["device_id"] for item in charging_tasks]


def get_not_recommended_now(readiness_list, available_time):
    # Collect optional actions that should be reconsidered
    # when no preparation time remains.
    not_recommended = []

    # Do not make timing decisions without a valid time value.
    if available_time is None or available_time < 0:
        return not_recommended

    # Only flag optional actions when the preparation window is over.
    if available_time == 0:
        for item in readiness_list:
            if item["priority"] == "Optional" and item["action_type"] != "none":
                not_recommended.append(
                    {
                        "device_id": item["device_id"],
                        "reason": "No preparation time remains. Reconsider optional actions.",
                    }
                )

    return not_recommended


def evaluate_planned_outage_plan(devices, time_until_outage_minutes=120):
    results = [
        evaluate_planned_outage(device, time_until_outage_minutes) for device in devices
    ]
    results.sort(
        key=lambda item: (item["action_type"] != "none", item["urgency_score"]),
        reverse=True,
    )
    readiness_list = [item.copy() for item in results if item["action_type"] != "none"]
    for number, item in enumerate(readiness_list, start=1):
        item["step"] = number
    safety_buffer = get_safety_buffer_minutes(time_until_outage_minutes)
    available_time = max(0, time_until_outage_minutes - safety_buffer)
    parallel_task_candidates = get_parallel_task_candidates(
        readiness_list, available_time
    )
    not_recommended_now = get_not_recommended_now(readiness_list, available_time)
    return {
        "mode": "planned_outage",
        "time_until_outage_minutes": time_until_outage_minutes,
        "device_count": len(devices),
        "action_count": len(readiness_list),
        "results": results,
        "readiness_list": readiness_list,
        "safety_buffer_minutes": safety_buffer,
        "available_preparation_minutes": available_time,
        "parallel_task_candidates": parallel_task_candidates,
        "not_recommended_now": not_recommended_now,
    }


def evaluate_device(device, mode="power_available"):
    if mode == "power_available":
        return evaluate_power_available(device)
    if mode == "planned_outage":
        return evaluate_planned_outage(device)
    if mode == "unexpected_outage":
        return evaluate_unexpected_outage(device)
    if mode == "power_restored":
        return evaluate_power_restored(device)

    return {"error": f"Unsupported mode: {mode}"}
