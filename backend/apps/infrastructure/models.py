from django.conf import settings
from django.db import models

from apps.geography.models import DistributionZone, Locality, Organization


class Reservoir(models.Model):
    class Status(models.TextChoices):
        OPERATIONAL = "operational", "Operational"
        LOW_LEVEL = "low_level", "Low Level Warning"
        CRITICAL = "critical", "Critical Level"
        MAINTENANCE = "maintenance", "Under Maintenance"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="reservoirs")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="reservoirs")
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    capacity_liters = models.BigIntegerField()
    current_level_liters = models.BigIntegerField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.OPERATIONAL, db_index=True)
    last_inspected_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    @property
    def fill_percentage(self):
        if not self.capacity_liters:
            return 0.0
        return round((self.current_level_liters / self.capacity_liters) * 100.0, 2)

    def __str__(self):
        return f"{self.name} ({self.code})"


class StorageTank(models.Model):
    class TankType(models.TextChoices):
        OVERHEAD = "overhead", "Overhead Water Tank"
        UNDERGROUND = "underground", "Underground Storage Tank"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="storage_tanks")
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name="storage_tanks")
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    tank_type = models.CharField(max_length=24, choices=TankType.choices, default=TankType.OVERHEAD)
    capacity_liters = models.BigIntegerField()
    current_level_liters = models.BigIntegerField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    status = models.CharField(max_length=24, default="operational", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    @property
    def fill_percentage(self):
        if not self.capacity_liters:
            return 0.0
        return round((self.current_level_liters / self.capacity_liters) * 100.0, 2)

    def __str__(self):
        return f"{self.name} ({self.tank_type})"


class PumpingStation(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="pumping_stations")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="pumping_stations")
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    max_flow_lpm = models.FloatField(help_text="Maximum flow rate in liters per minute")
    active_flow_lpm = models.FloatField(default=0.0)
    discharge_pressure_bar = models.DecimalField(max_digits=5, decimal_places=2, default=3.50)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    status = models.CharField(max_length=24, default="running", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Pipeline(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        SUSPECTED_LEAK = "suspected_leak", "Suspected Leak"
        CONFIRMED_LEAK = "confirmed_leak", "Confirmed Leak"
        REPAIRING = "repairing", "Under Repair"
        ISOLATED = "isolated", "Isolated / Closed"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="pipelines")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="pipelines")
    locality = models.ForeignKey(Locality, on_delete=models.SET_NULL, null=True, blank=True, related_name="pipelines")
    code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    material = models.CharField(max_length=64, default="Ductile Iron")
    diameter_mm = models.PositiveIntegerField(default=250)
    length_km = models.DecimalField(max_digits=7, decimal_places=2, default=2.50)
    upstream_flow_lpm = models.FloatField(default=0.0)
    downstream_flow_lpm = models.FloatField(default=0.0)
    start_lat = models.DecimalField(max_digits=9, decimal_places=6)
    start_lng = models.DecimalField(max_digits=9, decimal_places=6)
    end_lat = models.DecimalField(max_digits=9, decimal_places=6)
    end_lng = models.DecimalField(max_digits=9, decimal_places=6)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    installed_year = models.PositiveIntegerField(default=2018)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class Household(models.Model):
    class ConnectionType(models.TextChoices):
        RESIDENTIAL = "residential", "Residential Household"
        COMMERCIAL = "commercial", "Commercial Building"
        INSTITUTIONAL = "institutional", "Public / Institutional"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="households")
    locality = models.ForeignKey(Locality, on_delete=models.CASCADE, related_name="households")
    resident_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="households",
    )
    account_number = models.CharField(max_length=40, unique=True, db_index=True)
    connection_type = models.CharField(max_length=24, choices=ConnectionType.choices, default=ConnectionType.RESIDENTIAL)
    occupants_count = models.PositiveSmallIntegerField(default=4)
    address_line = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    is_vacant = models.BooleanField(default=False)
    monthly_tariff_per_kl = models.DecimalField(max_digits=8, decimal_places=2, default=18.50)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["account_number"]

    def __str__(self):
        return f"{self.account_number} ({self.locality.name})"


class WaterMeter(models.Model):
    class MeterStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        FAULTY = "faulty", "Faulty / Malfunctioning"
        TAMPERED = "tampered", "Suspected Tampering"
        INACTIVE = "inactive", "Inactive"

    household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name="meters")
    pipeline = models.ForeignKey(Pipeline, on_delete=models.SET_NULL, null=True, blank=True, related_name="meters")
    meter_serial = models.CharField(max_length=50, unique=True, db_index=True)
    manufacturer = models.CharField(max_length=80, default="AquaFlow SmartSense")
    meter_type = models.CharField(max_length=40, default="Ultrasonic AMI (Simulated IoT Ready)")
    is_simulated_iot = models.BooleanField(default=True, help_text="Explicitly marks simulated IoT meter streams vs physical hardware.")
    last_reading_value = models.FloatField(default=0.0)
    last_reading_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=24, choices=MeterStatus.choices, default=MeterStatus.ACTIVE, db_index=True)
    installed_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["meter_serial"]

    def __str__(self):
        return f"{self.meter_serial} ({self.household.account_number})"


class WaterSupplyRecord(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="supply_records")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="supply_records")
    locality = models.ForeignKey(Locality, on_delete=models.SET_NULL, null=True, blank=True, related_name="supply_records")
    reservoir = models.ForeignKey(Reservoir, on_delete=models.SET_NULL, null=True, blank=True, related_name="supply_records")
    supply_date = models.DateField(db_index=True)
    volume_supplied_liters = models.FloatField()
    volume_billed_consumed_liters = models.FloatField(default=0.0)
    distribution_loss_liters = models.FloatField(default=0.0)
    efficiency_pct = models.FloatField(default=100.0)
    pressure_avg_bar = models.FloatField(default=3.1)
    measurement_boundary_notes = models.CharField(
        max_length=255,
        default="Zone master outlet meter vs aggregated silver household meter readings",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("zone", "locality", "supply_date")
        ordering = ["-supply_date"]


class PipelineInspection(models.Model):
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name="inspections")
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="pipeline_inspections")
    inspection_date = models.DateTimeField(db_index=True)
    pressure_reading_bar = models.FloatField(default=3.0)
    physical_leak_confirmed = models.BooleanField(default=False)
    findings = models.TextField()
    photo_reference = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-inspection_date"]


class WorkOrder(models.Model):
    class Status(models.TextChoices):
        ASSIGNED = "assigned", "Assigned"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="work_orders")
    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="work_orders")
    pipeline = models.ForeignKey(Pipeline, on_delete=models.SET_NULL, null=True, blank=True, related_name="work_orders")
    meter = models.ForeignKey(WaterMeter, on_delete=models.SET_NULL, null=True, blank=True, related_name="work_orders")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_work_orders")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_work_orders")
    order_code = models.CharField(max_length=40, unique=True, db_index=True)
    title = models.CharField(max_length=180)
    description = models.TextField()
    priority = models.CharField(max_length=20, default="medium", db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ASSIGNED, db_index=True)
    scheduled_date = models.DateField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    field_notes = models.TextField(blank=True, default="")
    evidence_reference = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class MaintenanceRecord(models.Model):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.SET_NULL, null=True, blank=True, related_name="maintenance_records")
    pipeline = models.ForeignKey(Pipeline, on_delete=models.SET_NULL, null=True, blank=True, related_name="maintenance_records")
    meter = models.ForeignKey(WaterMeter, on_delete=models.SET_NULL, null=True, blank=True, related_name="maintenance_records")
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="maintenance_performed")
    activity_type = models.CharField(max_length=80)
    summary = models.TextField()
    cost_estimate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    water_loss_prevented_liters_day = models.FloatField(default=0.0)
    performed_at = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-performed_at"]
