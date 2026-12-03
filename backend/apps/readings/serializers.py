from rest_framework import serializers

from apps.readings.models import ConsumptionRecord, DataSource, IngestionJob, MeterReading


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = ["id", "organization", "name", "source_type", "endpoint_or_topic", "is_active", "is_simulated", "created_at"]


class IngestionJobSerializer(serializers.ModelSerializer):
    triggered_by_email = serializers.CharField(source="triggered_by.email", read_only=True, default="")

    class Meta:
        model = IngestionJob
        fields = [
            "id", "organization", "data_source", "triggered_by", "triggered_by_email",
            "job_code", "source_format", "file_name", "total_records",
            "accepted_records", "duplicate_records", "rejected_records",
            "status", "error_summary", "started_at", "finished_at",
        ]


class MeterReadingSerializer(serializers.ModelSerializer):
    meter_serial = serializers.CharField(source="meter.meter_serial", read_only=True)
    household_account = serializers.CharField(source="household.account_number", read_only=True)
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    locality_name = serializers.CharField(source="household.locality.name", read_only=True)

    class Meta:
        model = MeterReading
        fields = [
            "id", "meter", "meter_serial", "household", "household_account",
            "zone", "zone_name", "locality_name", "ingestion_job",
            "reading_timestamp", "previous_reading", "current_reading",
            "consumption_liters", "meter_status", "data_source",
            "idempotency_key", "is_validated", "created_at",
        ]


class ConsumptionRecordSerializer(serializers.ModelSerializer):
    household_account = serializers.CharField(source="household.account_number", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True)
    zone_name = serializers.CharField(source="zone.name", read_only=True)

    class Meta:
        model = ConsumptionRecord
        fields = [
            "id", "household", "household_account", "locality", "locality_name",
            "zone", "zone_name", "period_date", "total_liters",
            "peak_hour_liters", "baseline_expected_liters",
            "wastage_indicator_liters", "estimated_bill_amount", "created_at",
        ]
