from data_engineering.quality.rules_engine import validate_reading_values, compute_quality_score

def test_quality_rules():
    assert validate_reading_values(100.0, 250.0)[0] is True
    assert validate_reading_values(200.0, 150.0) == (False, "meter_rollback")
    assert validate_reading_values(100.0, 900000.0) == (False, "impossible_spike")
    assert compute_quality_score(10, 9) == 90.0
