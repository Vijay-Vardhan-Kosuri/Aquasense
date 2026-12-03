def is_meter_stuck(recent_readings: list[float]) -> bool:
    return len(recent_readings) >= 5 and len(set(recent_readings)) == 1 and recent_readings[0] > 0
