def classify_reservoir_status(fill_pct: float) -> str:
    if fill_pct < 20.0:
        return "critical"
    if fill_pct < 40.0:
        return "low_level"
    return "operational"
