from data_engineering.etl.unit_converter import to_liters
from data_engineering.etl.deduplicator import reading_fingerprint

def test_unit_conversion_and_dedup():
    assert to_liters(2.5, "kl") == 2500.0
    assert to_liters(1.0, "m3") == 1000.0
    h1 = reading_fingerprint("M1", "2026-12-01T00:00:00Z", 100.0)
    h2 = reading_fingerprint("M1", "2026-12-01T00:00:00Z", 100.0)
    assert h1 == h2
