from apps.geography.geo_validators import is_valid_coordinate, haversine_km
from apps.infrastructure.efficiency import compute_distribution_efficiency, compute_nrw_pct

def test_geo_and_efficiency():
    assert is_valid_coordinate(17.385, 78.486) is True
    assert is_valid_coordinate(99.0, 78.4) is False
    assert haversine_km(17.38, 78.48, 17.42, 78.48) > 0
    res = compute_distribution_efficiency(1000.0, 850.0)
    assert res["efficiency_pct"] == 85.0
    assert compute_nrw_pct(1000.0, 850.0) == 15.0
