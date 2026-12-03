from django.conf import settings
from django.db import models

from apps.geography.models import DistributionZone, Locality, Organization
from apps.infrastructure.models import Household, WaterMeter


class DataSource(models.Model):
    class SourceType(models.TextChoices):
        MANUAL = "manual", "Manual Field Entry"
        CSV_UPLOAD = "csv_upload", "CSV Batch Upload"
        EXCEL_UPLOAD = "excel_upload", "Excel Batch Upload"
        REST_API = "rest_api", "External REST API"
        SIMULATED_IOT = "simulated_iot", "Simulated IoT Generator (Demo)"
        IOT_GATEWAY = "iot_gateway", "Physical IoT / MQTT / Kafka Gateway"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="data_sources")
    name = models.CharField(max_length=120)
    source_type = models.CharField(max_length=32, choices=SourceType.choices)
    endpoint_or_topic = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(default=True)
    is_simulated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} [{self.source_type}]"


class IngestionJob(models.Model):
    class JobStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        PARTIAL = "partial", "Completed with Quarantined Rows"
        FAILED = "failed", "Failed"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="ingestion_jobs")
    data_source = models.ForeignKey(DataSource, on_delete=models.SET_NULL, null=True, blank=True, related_name="ingestion_jobs")
    triggered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="ingestion_jobs")
    job_code = models.CharField(max_length=48, unique=True, db_index=True)
    source_format = models.CharField(max_length=32, default="csv")
    file_name = models.CharField(max_length=200, blank=True, default="")
    total_records = models.PositiveIntegerField(default=0)
    accepted_records = models.PositiveIntegerField(default=0)
    duplicate_records = models.PositiveIntegerField(default=0)
    rejected_records = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=24, choices=JobStatus.choices, default=JobStatus.PENDING, db_index=True)
    error_summary = models.TextField(blank=True, default="")
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]


class MeterReading(models.Model):
    meter = models.ForeignKey(WaterMeter, on_delete=models.CASCADE, related_name="readings")
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name="readings")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="meter_readings")
    ingestion_job = models.ForeignKey(IngestionJob, on_delete=models.SET_NULL, null=True, blank=True, related_name="readings")
    reading_timestamp = models.DateTimeField(db_index=True)
    previous_reading = models.FloatField()
    current_reading = models.FloatField()
    consumption_liters = models.FloatField()
    meter_status = models.CharField(max_length=24, default="active")
    data_source = models.CharField(max_length=40, default="manual", db_index=True)
    idempotency_key = models.CharField(max_length=120, unique=True, db_index=True)
    is_validated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-reading_timestamp"]
        indexes = [
            models.Index(fields=["meter", "-reading_timestamp"], name="idx_reading_meter_ts"),
            models.Index(fields=["zone", "-reading_timestamp"], name="idx_reading_zone_ts"),
        ]


class ConsumptionRecord(models.Model):
    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name="consumption_records")
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name="consumption_records")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="consumption_records")
    period_date = models.DateField(db_index=True)
    total_liters = models.FloatField()
    peak_hour_liters = models.FloatField(default=0.0)
    baseline_expected_liters = models.FloatField(default=0.0)
    wastage_indicator_liters = models.FloatField(default=0.0)
    estimated_bill_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("household", "period_date")
        ordering = ["-period_date"]
