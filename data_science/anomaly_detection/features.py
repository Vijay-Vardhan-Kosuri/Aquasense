def build_anomaly_features(observed: float, expected: float, peak_liters: float, is_vacant: bool) -> list[float]:
    exp = max(float(expected), 1.0)
    obs = float(observed)
    return [obs, exp, obs / exp, float(peak_liters) / max(obs, 1.0), 1.0 if is_vacant else 0.0]

ANOMALY_FEATURE_NAMES = ["observed_liters", "expected_liters", "usage_ratio", "peak_share", "is_vacant"]
