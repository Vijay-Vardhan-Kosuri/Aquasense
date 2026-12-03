"""
Streaming Gateway Adapter Interfaces for future Kafka and MQTT real-time meter ingestion.
Decouples physical broker transport from the core Bronze/Silver/Gold ingestion pipeline.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable


class BaseMeterStreamAdapter(ABC):
    @abstractmethod
    def normalize_message(self, payload: dict) -> dict:
        """Convert broker message payload into AquaSense canonical reading row."""

    def ingest_messages(self, messages: Iterable[dict], organization, user=None):
        from apps.readings.services import ingest_reading_batch

        rows = [self.normalize_message(msg) for msg in messages]
        return ingest_reading_batch(rows, organization, user=user, source_format="iot_gateway")


class KafkaMeterStreamAdapter(BaseMeterStreamAdapter):
    """Adapter contract for Kafka topic `aquasense.meter.readings.v1`."""

    def __init__(self, bootstrap_servers: str = "localhost:9092", topic: str = "aquasense.meter.readings.v1"):
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic

    def normalize_message(self, payload: dict) -> dict:
        return {
            "meter_serial": payload["device_id"],
            "reading_timestamp": payload["event_ts"],
            "previous_reading": payload.get("prev_total_l"),
            "current_reading": payload["curr_total_l"],
            "unit": payload.get("unit", "L"),
            "meter_status": payload.get("status", "active"),
        }


class MqttMeterStreamAdapter(BaseMeterStreamAdapter):
    """Adapter contract for MQTT broker topics `aquasense/+/meters/+/telemetry`."""

    def __init__(self, broker_host: str = "localhost", broker_port: int = 1883):
        self.broker_host = broker_host
        self.broker_port = broker_port

    def normalize_message(self, payload: dict) -> dict:
        return {
            "meter_serial": payload["meter_serial"],
            "reading_timestamp": payload["timestamp"],
            "previous_reading": payload.get("previous_reading"),
            "current_reading": payload["current_reading"],
            "unit": payload.get("unit", "L"),
            "meter_status": payload.get("meter_status", "active"),
        }
