from rest_framework import serializers

from apps.infrastructure.models import (
    Household,
    MaintenanceRecord,
    Pipeline,
    PipelineInspection,
    PumpingStation,
    Reservoir,
    StorageTank,
    WaterMeter,
    WaterSupplyRecord,
    WorkOrder,
)


class ReservoirSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    fill_percentage = serializers.FloatField(read_only=True)

    class Meta:
        model = Reservoir
        fields = [
            "id", "organization", "zone", "zone_name", "name", "code",
            "capacity_liters", "current_level_liters", "fill_percentage",
            "latitude", "longitude", "status", "last_inspected_at", "created_at",
        ]


class StorageTankSerializer(serializers.ModelSerializer):
    locality_name = serializers.CharField(source="locality.name", read_only=True)
    fill_percentage = serializers.FloatField(read_only=True)

    class Meta:
        model = StorageTank
        fields = [
            "id", "organization", "locality", "locality_name", "name", "code",
            "tank_type", "capacity_liters", "current_level_liters", "fill_percentage",
            "latitude", "longitude", "status", "created_at",
        ]


class PumpingStationSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)

    class Meta:
        model = PumpingStation
        fields = [
            "id", "organization", "zone", "zone_name", "name", "code",
            "max_flow_lpm", "active_flow_lpm", "discharge_pressure_bar",
            "latitude", "longitude", "status", "created_at",
        ]


class PipelineSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True, default="")
    flow_delta_lpm = serializers.SerializerMethodField()

    class Meta:
        model = Pipeline
        fields = [
            "id", "organization", "zone", "zone_name", "locality", "locality_name",
            "code", "name", "material", "diameter_mm", "length_km",
            "upstream_flow_lpm", "downstream_flow_lpm", "flow_delta_lpm",
            "start_lat", "start_lng", "end_lat", "end_lng",
            "status", "installed_year", "created_at",
        ]

    def get_flow_delta_lpm(self, obj):
        return round(obj.upstream_flow_lpm - obj.downstream_flow_lpm, 2)


class HouseholdSerializer(serializers.ModelSerializer):
    locality_name = serializers.CharField(source="locality.name", read_only=True)
    zone_id = serializers.IntegerField(source="locality.zone_id", read_only=True)
    zone_name = serializers.CharField(source="locality.zone.name", read_only=True)
    resident_name = serializers.CharField(source="resident_user.full_name", read_only=True, default="")

    class Meta:
        model = Household
        fields = [
            "id", "organization", "locality", "locality_name", "zone_id", "zone_name",
            "resident_user", "resident_name", "account_number", "connection_type",
            "occupants_count", "address_line", "latitude", "longitude",
            "is_vacant", "monthly_tariff_per_kl", "is_active", "created_at",
        ]


class WaterMeterSerializer(serializers.ModelSerializer):
    household_account = serializers.CharField(source="household.account_number", read_only=True)
    locality_name = serializers.CharField(source="household.locality.name", read_only=True)
    zone_name = serializers.CharField(source="household.locality.zone.name", read_only=True)

    class Meta:
        model = WaterMeter
        fields = [
            "id", "household", "household_account", "locality_name", "zone_name",
            "pipeline", "meter_serial", "manufacturer", "meter_type",
            "is_simulated_iot", "last_reading_value", "last_reading_at",
            "status", "installed_at", "created_at",
        ]


class WaterSupplyRecordSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True, default="")

    class Meta:
        model = WaterSupplyRecord
        fields = [
            "id", "organization", "zone", "zone_name", "locality", "locality_name",
            "reservoir", "supply_date", "volume_supplied_liters",
            "volume_billed_consumed_liters", "distribution_loss_liters",
            "efficiency_pct", "pressure_avg_bar", "measurement_boundary_notes", "created_at",
        ]


class PipelineInspectionSerializer(serializers.ModelSerializer):
    pipeline_code = serializers.CharField(source="pipeline.code", read_only=True)
    inspector_name = serializers.CharField(source="inspector.full_name", read_only=True, default="")

    class Meta:
        model = PipelineInspection
        fields = [
            "id", "pipeline", "pipeline_code", "inspector", "inspector_name",
            "inspection_date", "pressure_reading_bar", "physical_leak_confirmed",
            "findings", "photo_reference", "created_at",
        ]


class WorkOrderSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.full_name", read_only=True, default="")
    pipeline_code = serializers.CharField(source="pipeline.code", read_only=True, default="")
    meter_serial = serializers.CharField(source="meter.meter_serial", read_only=True, default="")

    class Meta:
        model = WorkOrder
        fields = [
            "id", "organization", "zone", "zone_name", "pipeline", "pipeline_code",
            "meter", "meter_serial", "assigned_to", "assigned_to_name",
            "created_by", "order_code", "title", "description",
            "priority", "status", "scheduled_date", "completed_at",
            "field_notes", "evidence_reference", "created_at",
        ]


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    performed_by_name = serializers.CharField(source="performed_by.full_name", read_only=True, default="")
    pipeline_code = serializers.CharField(source="pipeline.code", read_only=True, default="")

    class Meta:
        model = MaintenanceRecord
        fields = [
            "id", "work_order", "pipeline", "pipeline_code", "meter",
            "performed_by", "performed_by_name", "activity_type", "summary",
            "cost_estimate", "water_loss_prevented_liters_day", "performed_at", "created_at",
        ]
