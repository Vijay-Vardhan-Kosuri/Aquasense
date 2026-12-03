def estimate_autonomy_hours(current_liters: float, demand_lph: float) -> float:
    if demand_lph <= 0:
        return 0.0
    return round(current_liters / demand_lph, 2)
