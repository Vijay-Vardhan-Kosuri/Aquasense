from django.conf import settings
from django.db import models

from apps.geography.models import DistributionZone, Locality, Organization
from apps.infrastructure.models import Household, WaterMeter


class Alert(models.Model):
    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Category(models.TextChoices):
        POTENTIAL_LEAKAGE = "potential_leakage", "Potential Leakage"
        ABNORMAL_CONSUMPTION = "abnormal_consumption", "Abnormal Consumption"
        LOW_RESERVOIR = "low_reservoir", "Low Reservoir Level"
        UNUSUAL_DEMAND = "unusual_demand", "Unusual Demand Spike"
        SUPPLY_INTERRUPTION = "supply_interruption", "Water Supply Interruption"
        PIPELINE_FAILURE = "pipeline_failure", "Pipeline Failure"
        INGESTION_FAILURE = "ingestion_failure", "Data Ingestion Failure"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="alerts")
    zone = models.ForeignKey(DistributionZone, on_delete=models.SET_NULL, null=True, blank=True, related_name="alerts")
    locality = models.ForeignKey(Locality, on_delete=models.SET_NULL, null=True, blank=True, related_name="alerts")
    assigned_authority = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_alerts")
    alert_code = models.CharField(max_length=40, unique=True, db_index=True)
    severity = models.CharField(max_length=16, choices=Severity.choices, default=Severity.MEDIUM, db_index=True)
    category = models.CharField(max_length=32, choices=Category.choices, default=Category.POTENTIAL_LEAKAGE, db_index=True)
    location_label = models.CharField(max_length=180)
    description = models.TextField()
    is_acknowledged = models.BooleanField(default=False, db_index=True)
    acknowledged_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="acknowledged_alerts")
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    is_resolved = models.BooleanField(default=False, db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    escalation_history = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    alert = models.ForeignKey(Alert, on_delete=models.SET_NULL, null=True, blank=True, related_name="notifications")
    title = models.CharField(max_length=180)
    message = models.TextField()
    channel = models.CharField(max_length=24, default="in_app")
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Complaint(models.Model):
    class Category(models.TextChoices):
        WATER_LEAKAGE = "water_leakage", "Water Leakage"
        NO_WATER_SUPPLY = "no_water_supply", "No Water Supply"
        LOW_PRESSURE = "low_pressure", "Low Water Pressure"
        DAMAGED_METER = "damaged_meter", "Damaged Water Meter"
        CONTAMINATED_WATER = "contaminated_water", "Contaminated Water"
        UNEXPECTED_CONSUMPTION = "unexpected_consumption", "Unexpected Consumption / Billing"

    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        ASSIGNED = "assigned", "Assigned"
        INVESTIGATING = "investigating", "Investigating"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="complaints")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="complaints")
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name="complaints")
    household = models.ForeignKey(Household, on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")
    meter = models.ForeignKey(WaterMeter, on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submitted_complaints")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_complaints")
    ticket_number = models.CharField(max_length=40, unique=True, db_index=True)
    category = models.CharField(max_length=32, choices=Category.choices, db_index=True)
    subject = models.CharField(max_length=180)
    description = models.TextField()
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.SUBMITTED, db_index=True)
    investigation_notes = models.TextField(blank=True, default="")
    resolution_notes = models.TextField(blank=True, default="")
    history = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]


class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs")
    actor_email = models.CharField(max_length=150, blank=True, default="")
    actor_role = models.CharField(max_length=40, blank=True, default="")
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs")
    action = models.CharField(max_length=80, db_index=True)
    resource_type = models.CharField(max_length=80, db_index=True)
    resource_id = models.CharField(max_length=64, blank=True, default="")
    details = models.JSONField(default=dict)
    ip_address = models.CharField(max_length=64, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
