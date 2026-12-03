from django.conf import settings
from django.db import models

from apps.geography.models import DistributionZone, Locality, Organization
from apps.infrastructure.models import Household, Pipeline, WaterMeter


class PipelineExecution(models.Model):
    class Status(models.TextChoices):
        SUCCESS = "success", "Success"
        PARTIAL = "partial", "Partial Success"
        FAILED = "failed", "Failed"
        RETRYING = "retrying", "Retrying"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True, related_name="pipeline_executions")
    pipeline_name = models.CharField(max_length=120, db_index=True)
    dag_id = models.CharField(max_length=120, default="aquasense_medallion_etl")
    run_mode = models.CharField(max_length=32, default="incremental")
    retry_count = models.PositiveSmallIntegerField(default=0)
    bronze_rows = models.PositiveIntegerField(default=0)
    silver_rows = models.PositiveIntegerField(default=0)
    gold_rows = models.PositiveIntegerField(default=0)
    quarantined_rows = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.SUCCESS, db_index=True)
    error_message = models.TextField(blank=True, default="")
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]


class DataQualityResult(models.Model):
    pipeline_execution = models.ForeignKey(PipelineExecution, on_delete=models.CASCADE, related_name="quality_results")
    checked_at = models.DateTimeField(auto_now_add=True)
    total_checked = models.PositiveIntegerField(default=0)
    valid_records = models.PositiveIntegerField(default=0)
    missing_value_count = models.PositiveIntegerField(default=0)
    duplicate_count = models.PositiveIntegerField(default=0)
    invalid_timestamp_count = models.PositiveIntegerField(default=0)
    impossible_reading_count = models.PositiveIntegerField(default=0)
    quality_score_pct = models.FloatField(default=100.0)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-checked_at"]


class BronzeMeterReading(models.Model):
    """Raw immutable bronze layer record preserving original ingested payload."""
    pipeline_execution = models.ForeignKey(PipelineExecution, on_delete=models.SET_NULL, null=True, blank=True, related_name="bronze_rows_set")
    raw_meter_serial = models.CharField(max_length=80, db_index=True)
    raw_household_account = models.CharField(max_length=80, blank=True, default="")
    raw_timestamp = models.CharField(max_length=80)
    raw_previous_reading = models.CharField(max_length=64, blank=True, default="")
    raw_current_reading = models.CharField(max_length=64, blank=True, default="")
    raw_unit = models.CharField(max_length=24, default="L")
    source_name = models.CharField(max_length=64, default="manual")
    raw_payload = models.JSONField(default=dict)
    ingested_at = models.DateTimeField(auto_now_add=True, db_index=True)
    processed_to_silver = models.BooleanField(default=False, db_index=True)
    quarantine_reason = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        ordering = ["-ingested_at"]


class SilverMeterReading(models.Model):
    """Validated, deduplicated, unit-standardized & geo-enriched reading."""
    bronze_record = models.OneToOneField(BronzeMeterReading, on_delete=models.SET_NULL, null=True, blank=True, related_name="silver_record")
    meter = models.ForeignKey(WaterMeter, on_delete=models.CASCADE, related_name="silver_readings")
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name="silver_readings")
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name="silver_readings")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="silver_readings")
    reading_timestamp = models.DateTimeField(db_index=True)
    standardized_consumption_liters = models.FloatField()
    meter_status = models.CharField(max_length=24, default="active")
    dedup_hash = models.CharField(max_length=64, unique=True, db_index=True)
    data_source = models.CharField(max_length=40, default="manual")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-reading_timestamp"]


class GoldConsumptionAggregate(models.Model):
    """Analytical warehouse aggregate powering dashboards and demand forecasting."""
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="gold_aggregates")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="gold_aggregates")
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name="gold_aggregates")
    agg_date = models.DateField(db_index=True)
    active_households = models.PositiveIntegerField(default=0)
    total_consumption_liters = models.FloatField(default=0.0)
    avg_household_liters = models.FloatField(default=0.0)
    peak_consumption_liters = models.FloatField(default=0.0)
    estimated_loss_liters = models.FloatField(default=0.0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("locality", "agg_date")
        ordering = ["-agg_date"]


class LeakageIncident(models.Model):
    class RiskLevel(models.TextChoices):
        LOW = "low", "Low Risk"
        MEDIUM = "medium", "Medium Risk"
        HIGH = "high", "High Risk"
        CRITICAL = "critical", "Critical Risk"

    class InvestigationStatus(models.TextChoices):
        OPEN = "open", "Open / Suspected"
        ASSIGNED = "assigned", "Assigned to Engineer"
        INVESTIGATING = "investigating", "Under Field Investigation"
        CONFIRMED_LEAK = "confirmed_leak", "Confirmed Physical Leak"
        FALSE_POSITIVE = "false_positive", "Closed - Non-Leak Usage"
        RESOLVED = "resolved", "Resolved & Verified"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="leakage_incidents")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="leakage_incidents")
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name="leakage_incidents")
    meter = models.ForeignKey(WaterMeter, on_delete=models.SET_NULL, null=True, blank=True, related_name="leakage_incidents")
    pipeline = models.ForeignKey(Pipeline, on_delete=models.SET_NULL, null=True, blank=True, related_name="leakage_incidents")
    assigned_engineer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_leak_incidents")
    incident_code = models.CharField(max_length=40, unique=True, db_index=True)
    anomaly_category = models.CharField(max_length=80, default="sudden_consumption_spike")
    detected_at = models.DateTimeField(db_index=True)
    observed_consumption_liters = models.FloatField()
    expected_consumption_liters = models.FloatField()
    anomaly_score = models.FloatField()
    risk_classification = models.CharField(max_length=16, choices=RiskLevel.choices, default=RiskLevel.MEDIUM, db_index=True)
    investigation_status = models.CharField(max_length=24, choices=InvestigationStatus.choices, default=InvestigationStatus.OPEN, db_index=True)
    is_confirmed_physical_leak = models.BooleanField(default=False)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    resolution_details = models.TextField(blank=True, default="")
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-detected_at"]


class AnomalyDetectionResult(models.Model):
    incident = models.ForeignKey(LeakageIncident, on_delete=models.SET_NULL, null=True, blank=True, related_name="model_results")
    meter = models.ForeignKey(WaterMeter, on_delete=models.CASCADE, related_name="anomaly_results")
    model_name = models.CharField(max_length=80, default="IsolationForest")
    model_version = models.CharField(max_length=32, default="v1.0.0")
    evaluated_at = models.DateTimeField(auto_now_add=True)
    raw_score = models.FloatField()
    is_anomaly = models.BooleanField(default=False, db_index=True)
    feature_snapshot = models.JSONField(default=dict)

    class Meta:
        ordering = ["-evaluated_at"]


class ForecastResult(models.Model):
    class Horizon(models.TextChoices):
        NEXT_DAY = "next_day", "Next Day"
        NEXT_WEEK = "next_week", "Next Week"
        NEXT_MONTH = "next_month", "Next Month"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="forecasts")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="forecasts")
    locality = models.ForeignKey(Locality, on_delete=models.SET_NULL, null=True, blank=True, related_name="forecasts")
    horizon = models.CharField(max_length=24, choices=Horizon.choices, default=Horizon.NEXT_DAY, db_index=True)
    target_date = models.DateField(db_index=True)
    predicted_consumption_liters = models.FloatField()
    historical_baseline_liters = models.FloatField(default=0.0)
    confidence_lower_liters = models.FloatField(default=0.0)
    confidence_upper_liters = models.FloatField(default=0.0)
    mae = models.FloatField(default=0.0)
    rmse = models.FloatField(default=0.0)
    r2_score = models.FloatField(default=0.0)
    model_name = models.CharField(max_length=80, default="GradientBoostingRegressor")
    model_version = models.CharField(max_length=32, default="v1.0.0")
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["target_date", "horizon"]
