def validate_reading_values(prev_val: float, curr_val: float, max_delta: float = 500000.0) -> tuple[bool, str]:
    if prev_val < 0 or curr_val < 0:
        return False, "negative_reading"
    if curr_val < prev_val:
        return False, "meter_rollback"
    if (curr_val - prev_val) > max_delta:
        return False, "impossible_spike"
    return True, "valid"

def compute_quality_score(total: int, valid: int) -> float:
    return round((valid / max(total, 1)) * 100.0, 2)
