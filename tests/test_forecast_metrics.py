import numpy as np
from data_science.forecasting.feature_builder import build_lag_row
from data_science.forecasting.metrics import evaluate_forecast, compute_mape

def test_forecast_metrics():
    row = build_lag_row([100, 110, 120, 130, 140, 150, 160], 2)
    assert len(row) == 5 and row[0] == 160
    res = evaluate_forecast([100, 200], [110, 190])
    assert res["mae"] == 10.0
    assert compute_mape([100, 200], [110, 180]) == 10.0
