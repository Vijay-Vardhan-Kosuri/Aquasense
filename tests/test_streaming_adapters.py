from data_engineering.streaming.gateway_adapter import KafkaMeterStreamAdapter, MqttMeterStreamAdapter
from data_engineering.streaming.mqtt_router import parse_mqtt_topic

def test_streaming_adapters():
    k = KafkaMeterStreamAdapter().normalize_message({"device_id": "M1", "event_ts": "2026-12-01T00:00:00Z", "curr_total_l": 500})
    assert k["meter_serial"] == "M1" and k["current_reading"] == 500
    m = MqttMeterStreamAdapter().normalize_message({"meter_serial": "M2", "timestamp": "2026-12-01T00:00:00Z", "current_reading": 600})
    assert m["meter_serial"] == "M2"
    assert parse_mqtt_topic("aquasense/MJB/meters/MTR-1/telemetry")["meter_serial"] == "MTR-1"
