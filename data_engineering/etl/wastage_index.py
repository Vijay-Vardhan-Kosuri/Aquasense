def compute_wastage_index(observed_liters: float, baseline_liters: float) -> float:
    if baseline_liters <= 0:
        return 0.0
    return round(max((observed_liters - baseline_liters) / baseline_liters, 0.0), 3)
