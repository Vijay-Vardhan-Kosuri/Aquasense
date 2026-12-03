def check_vacant_flow(is_vacant: bool, observed_liters: float, threshold: float = 50.0) -> bool:
    return bool(is_vacant and float(observed_liters) > threshold)
