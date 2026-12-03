from rest_framework import serializers

from apps.intelligence.models import (
    AnomalyDetectionResult,
    BronzeMeterReading,
    DataQualityResult,
    ForecastResult,
    GoldConsumptionAggregate,
    LeakageIncident,
    PipelineExecution,
    SilverMeterReading,
)


class PipelineExecutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PipelineExecution
        fields = [
            "id", "organization", "pipeline_name", "dag_id", "run_mode",
            "retry_count", "bronze_rows", "silver_rows", "gold_rows",
            "quarantined_rows", "status", "error_message", "started_at", "completed_at",
        ]


class DataQualityResultSerializer(serializers.ModelSerializer):
    pipeline_name = serializers.CharField(source="pipeline_execution.pipeline_name", read_only=True)

    class Meta:
        model = DataQualityResult
        fields = [
            "id", "pipeline_execution", "pipeline_name", "checked_at",
            "total_checked", "valid_records", "missing_value_count",
            "duplicate_count", "invalid_timestamp_count", "impossible_reading_count",
            "quality_score_pct", "notes",
        ]


class GoldConsumptionAggregateSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True)

    class Meta:
        model = GoldConsumptionAggregate
        fields = [
            "id", "organization", "zone", "zone_name", "locality", "locality_name",
            "agg_date", "active_households", "total_consumption_liters",
            "avg_household_liters", "peak_consumption_liters", "estimated_loss_liters",
            "updated_at",
        ]


class LeakageIncidentSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True)
    meter_serial = serializers.CharField(source="meter.meter_serial", read_only=True, default="")
    pipeline_code = serializers.CharField(source="pipeline.code", read_only=True, default="")
    assigned_engineer_name = serializers.CharField(source="assigned_engineer.full_name", read_only=True, default="")

    class Meta:
        model = LeakageIncident
        fields = [
            "id", "organization", "zone", "zone_name", "locality", "locality_name",
            "meter", "meter_serial", "pipeline", "pipeline_code",
            "assigned_engineer", "assigned_engineer_name",
            "incident_code", "anomaly_category", "detected_at",
            "observed_consumption_liters", "expected_consumption_liters",
            "anomaly_score", "risk_classification", "investigation_status",
            "is_confirmed_physical_leak", "latitude", "longitude",
            "resolution_details", "resolved_at", "created_at",
        ]


class AnomalyDetectionResultSerializer(serializers.ModelSerializer):
    meter_serial = serializers.CharField(source="meter.meter_serial", read_only=True)

    class Meta:
        model = AnomalyDetectionResult
        fields = [
            "id", "incident", "meter", "meter_serial", "model_name",
            "model_version", "evaluated_at", "raw_score", "is_anomaly", "feature_snapshot",
        ]


class ForecastResultSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True, default="")

    class Meta:
        model = ForecastResult
        fields = [
            "id", "organization", "zone", "zone_name", "locality", "locality_name",
            "horizon", "target_date", "predicted_consumption_liters",
            "historical_baseline_liters", "confidence_lower_liters", "confidence_upper_liters",
            "mae", "rmse", "r2_score", "model_name", "model_version", "generated_at",
        ]


class BronzeMeterReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = BronzeMeterReading
        fields = [
            "id", "raw_meter_serial", "raw_household_account", "raw_timestamp",
            "raw_previous_reading", "raw_current_reading", "raw_unit",
            "source_name", "ingested_at", "processed_to_silver", "quarantine_reason",
        ]


class SilverMeterReadingSerializer(serializers.ModelSerializer):
    meter_serial = serializers.CharField(source="meter.meter_serial", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True)

    class Meta:
        model = SilverMeterReading
        fields = [
            "id", "meter", "meter_serial", "locality_name", "reading_timestamp",
            "standardized_consumption_liters", "meter_status", "data_source", "created_at",
        ]
