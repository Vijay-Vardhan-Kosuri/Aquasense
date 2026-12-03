# AquaSense Data Engineering Pipeline & Machine Learning Guide

## Medallion Architecture
- **Bronze (`BronzeMeterReading`)**: Immutable raw payloads preserving source format, unit, raw timestamps, and quarantine diagnostics.
- **Silver (`SilverMeterReading`)**: Validated, unit-standardized (converted to Liters), deduplicated via SHA-256 `dedup_hash`, and geo-enriched records.
- **Gold (`GoldConsumptionAggregate`)**: Daily locality- and zone-level aggregates tracking active households, total/average/peak consumption, and estimated distribution losses.

## Machine Learning Models
1. **Leakage & Anomaly Detection (`data_science/anomaly_detection/isolation_forest_detector.py`)**:
   - Algorithm: `scikit-learn` `IsolationForest` (`n_estimators=120`, `contamination=0.08`).
   - Features: Observed consumption, expected occupancy baseline, usage ratio, peak-hour share, vacancy indicator.
   - Risk Levels: `low`, `medium`, `high`, `critical`. Distinguishes suspected anomalies from confirmed physical leaks.
2. **Demand Forecasting (`data_science/forecasting/demand_forecaster.py`)**:
   - Algorithm: `GradientBoostingRegressor` with lag-1, lag-2, lag-3, 7-day rolling mean, and day-of-week features.
   - Horizons: `next_day`, `next_week`, `next_month`.
   - Evaluation Metrics stored per run: `MAE`, `RMSE`, `R²`, `model_version`.
