import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

def evaluate_forecast(y_true, y_pred) -> dict:
    yt, yp = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    mae = float(mean_absolute_error(yt, yp))
    rmse = float(np.sqrt(mean_squared_error(yt, yp)))
    return {"mae": round(mae, 2), "rmse": round(rmse, 2)}

def compute_mape(y_true, y_pred) -> float:
    yt, yp = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    denom = np.where(yt == 0, 1.0, yt)
    return round(float(np.mean(np.abs((yt - yp) / denom)) * 100.0), 2)
