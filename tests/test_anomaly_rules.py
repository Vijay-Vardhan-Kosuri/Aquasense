from data_science.anomaly_detection.features import build_anomaly_features
from data_science.anomaly_detection.vacant_flow_rule import check_vacant_flow
from data_science.anomaly_detection.flow_mismatch_rule import is_flow_mismatch
from data_science.anomaly_detection.meter_fault_detector import is_meter_stuck

def test_anomaly_rules():
    feats = build_anomaly_features(1200.0, 500.0, 300.0, False)
    assert feats[2] == 2.4
    assert check_vacant_flow(True, 120.0) is True
    assert is_flow_mismatch(1000.0, 700.0) is True
    assert is_meter_stuck([100, 100, 100, 100, 100]) is True
