from data_engineering.etl.wastage_index import compute_wastage_index
from data_engineering.etl.peak_detector import identify_peak_period

def test_wastage_and_peak():
    assert compute_wastage_index(750.0, 500.0) == 0.5
    peak = identify_peak_period([{"period": "08:00", "total_liters": 400}, {"period": "18:00", "total_liters": 900}])
    assert peak["period"] == "18:00"
