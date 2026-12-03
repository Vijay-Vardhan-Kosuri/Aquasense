import pandas as pd
def build_sample_dataframe(meter_serials: list[str]) -> pd.DataFrame:
    return pd.DataFrame([{"meter_serial": s, "previous_reading": 1000.0, "current_reading": 1420.0, "unit": "L"} for s in meter_serials])
