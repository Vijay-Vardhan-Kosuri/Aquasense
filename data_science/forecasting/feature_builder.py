import numpy as np

def build_lag_row(history: list[float], weekday: int) -> list[float]:
    return [history[-1], history[-2], history[-3], float(np.mean(history[-7:])), float(weekday)]

FORECAST_FEATURES = ["lag_1", "lag_2", "lag_3", "rolling_7d_mean", "day_of_week"]
