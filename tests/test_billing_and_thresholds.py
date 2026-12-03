from apps.infrastructure.billing import estimate_water_bill, apply_conservation_rebate
from apps.infrastructure.reservoir_thresholds import classify_reservoir_status

def test_billing_and_reservoir():
    bill = estimate_water_bill(2000.0, 20.0)
    assert bill == 40.0
    assert apply_conservation_rebate(bill, 0.0) == 38.0
    assert classify_reservoir_status(15.0) == "critical"
    assert classify_reservoir_status(35.0) == "low_level"
    assert classify_reservoir_status(75.0) == "operational"
