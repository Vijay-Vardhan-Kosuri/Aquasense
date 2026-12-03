def identify_peak_period(series: list[dict]) -> dict | None:
    if not series:
        return None
    return max(series, key=lambda x: x.get("total_liters", 0.0))
