from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import RoleCode
from apps.accounts.permissions import RoleRequiredPermission, scope_queryset_for_user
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
from apps.infrastructure.serializers import (
    HouseholdSerializer,
    MaintenanceRecordSerializer,
    PipelineInspectionSerializer,
    PipelineSerializer,
    PumpingStationSerializer,
    ReservoirSerializer,
    StorageTankSerializer,
    WaterMeterSerializer,
    WaterSupplyRecordSerializer,
    WorkOrderSerializer,
)
from apps.intelligence.models import LeakageIncident
from apps.operations.audit import record_audit_log


class ReservoirViewSet(viewsets.ModelViewSet):
    queryset = Reservoir.objects.select_related("organization", "zone").all()
    serializer_class = ReservoirSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "infrastructure.manage",
        "update": "infrastructure.manage",
        "partial_update": "infrastructure.manage",
        "destroy": "infrastructure.manage",
    }
    filterset_fields = ["organization", "zone", "status"]
    search_fields = ["name", "code"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")


class StorageTankViewSet(viewsets.ModelViewSet):
    queryset = StorageTank.objects.select_related("organization", "locality", "locality__zone").all()
    serializer_class = StorageTankSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "infrastructure.manage",
        "update": "infrastructure.manage",
        "partial_update": "infrastructure.manage",
        "destroy": "infrastructure.manage",
    }
    filterset_fields = ["organization", "locality", "tank_type", "status"]
    search_fields = ["name", "code"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="locality__zone")


class PumpingStationViewSet(viewsets.ModelViewSet):
    queryset = PumpingStation.objects.select_related("organization", "zone").all()
    serializer_class = PumpingStationSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "infrastructure.manage",
        "update": "infrastructure.manage",
        "partial_update": "infrastructure.manage",
        "destroy": "infrastructure.manage",
    }
    filterset_fields = ["organization", "zone", "status"]
    search_fields = ["name", "code"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")


class PipelineViewSet(viewsets.ModelViewSet):
    queryset = Pipeline.objects.select_related("organization", "zone", "locality").all()
    serializer_class = PipelineSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "infrastructure.manage",
        "update": "infrastructure.manage",
        "partial_update": "infrastructure.manage",
        "destroy": "infrastructure.manage",
    }
    filterset_fields = ["organization", "zone", "locality", "status"]
    search_fields = ["name", "code", "material"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")


class HouseholdViewSet(viewsets.ModelViewSet):
    queryset = Household.objects.select_related("organization", "locality", "locality__zone", "resident_user").all()
    serializer_class = HouseholdSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "readings.view",
        "retrieve": "readings.view",
        "create": "infrastructure.manage",
        "update": "infrastructure.manage",
        "partial_update": "infrastructure.manage",
        "destroy": "infrastructure.manage",
    }
    filterset_fields = ["organization", "locality", "connection_type", "is_vacant", "is_active"]
    search_fields = ["account_number", "address_line"]

    def get_queryset(self):
        return scope_queryset_for_user(
            super().get_queryset(),
            self.request.user,
            org_field="organization",
            zone_field="locality__zone",
            resident_field="resident_user",
        )


class WaterMeterViewSet(viewsets.ModelViewSet):
    queryset = WaterMeter.objects.select_related("household", "household__locality", "household__locality__zone", "pipeline").all()
    serializer_class = WaterMeterSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "readings.view",
        "retrieve": "readings.view",
        "create": "infrastructure.manage",
        "update": "infrastructure.manage",
        "partial_update": "infrastructure.manage",
        "destroy": "infrastructure.manage",
    }
    filterset_fields = ["status", "is_simulated_iot", "household__locality", "household__locality__zone"]
    search_fields = ["meter_serial", "household__account_number"]

    def get_queryset(self):
        return scope_queryset_for_user(
            super().get_queryset(),
            self.request.user,
            org_field="household__organization",
            zone_field="household__locality__zone",
            resident_field="household__resident_user",
        )


class WaterSupplyRecordViewSet(viewsets.ModelViewSet):
    queryset = WaterSupplyRecord.objects.select_related("organization", "zone", "locality", "reservoir").all()
    serializer_class = WaterSupplyRecordSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "infrastructure.manage",
        "update": "infrastructure.manage",
        "partial_update": "infrastructure.manage",
        "destroy": "infrastructure.manage",
    }
    filterset_fields = ["organization", "zone", "locality", "supply_date"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")


class PipelineInspectionViewSet(viewsets.ModelViewSet):
    queryset = PipelineInspection.objects.select_related("pipeline", "pipeline__organization", "pipeline__zone", "inspector").all()
    serializer_class = PipelineInspectionSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "workorders.execute",
        "update": "workorders.execute",
        "partial_update": "workorders.execute",
    }
    filterset_fields = ["pipeline", "physical_leak_confirmed"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="pipeline__organization", zone_field="pipeline__zone")

    def perform_create(self, serializer):
        obj = serializer.save(inspector=self.request.user)
        if obj.physical_leak_confirmed:
            obj.pipeline.status = Pipeline.Status.CONFIRMED_LEAK
            obj.pipeline.save(update_fields=["status"])
        record_audit_log(self.request.user, "PIPELINE_INSPECTION", "PipelineInspection", obj.id, {"pipeline": obj.pipeline.code}, request=self.request)


class WorkOrderViewSet(viewsets.ModelViewSet):
    queryset = WorkOrder.objects.select_related("organization", "zone", "pipeline", "meter", "assigned_to").all()
    serializer_class = WorkOrderSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "workorders.manage",
        "update": "workorders.execute",
        "partial_update": "workorders.execute",
        "destroy": "workorders.manage",
    }
    filterset_fields = ["organization", "zone", "status", "priority", "assigned_to"]
    search_fields = ["order_code", "title", "description"]

    def get_queryset(self):
        qs = scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")
        if self.request.user.role_code in (RoleCode.FIELD_ENGINEER, RoleCode.FIELD_TECHNICIAN):
            return qs.filter(assigned_to=self.request.user)
        return qs

    def perform_create(self, serializer):
        obj = serializer.save(created_by=self.request.user)
        record_audit_log(self.request.user, "WORK_ORDER_CREATED", "WorkOrder", obj.id, {"order_code": obj.order_code}, request=self.request)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        wo = self.get_object()
        wo.status = WorkOrder.Status.COMPLETED
        wo.completed_at = timezone.now()
        wo.field_notes = request.data.get("field_notes", wo.field_notes)
        wo.evidence_reference = request.data.get("evidence_reference", wo.evidence_reference)
        wo.save()
        record_audit_log(request.user, "WORK_ORDER_COMPLETED", "WorkOrder", wo.id, {"order_code": wo.order_code}, request=request)
        return Response(WorkOrderSerializer(wo).data)


class MaintenanceRecordViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceRecord.objects.select_related("work_order", "pipeline", "meter", "performed_by").all()
    serializer_class = MaintenanceRecordSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "infrastructure.view",
        "retrieve": "infrastructure.view",
        "create": "workorders.execute",
        "update": "workorders.execute",
    }

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="pipeline__organization", zone_field="pipeline__zone")

    def perform_create(self, serializer):
        obj = serializer.save(performed_by=self.request.user)
        record_audit_log(self.request.user, "MAINTENANCE_LOGGED", "MaintenanceRecord", obj.id, {"activity_type": obj.activity_type}, request=self.request)


class InfrastructureMapView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "infrastructure.view"

    def get(self, request):
        user = request.user
        reservoirs = ReservoirSerializer(
            scope_queryset_for_user(Reservoir.objects.all(), user, org_field="organization", zone_field="zone"),
            many=True,
        ).data
        tanks = StorageTankSerializer(
            scope_queryset_for_user(StorageTank.objects.all(), user, org_field="organization", zone_field="locality__zone"),
            many=True,
        ).data
        pumps = PumpingStationSerializer(
            scope_queryset_for_user(PumpingStation.objects.all(), user, org_field="organization", zone_field="zone"),
            many=True,
        ).data
        pipelines = PipelineSerializer(
            scope_queryset_for_user(Pipeline.objects.all(), user, org_field="organization", zone_field="zone"),
            many=True,
        ).data
        incidents = list(
            scope_queryset_for_user(
                LeakageIncident.objects.exclude(investigation_status=LeakageIncident.InvestigationStatus.RESOLVED),
                user,
                org_field="organization",
                zone_field="zone",
            ).values(
                "id",
                "incident_code",
                "risk_classification",
                "investigation_status",
                "latitude",
                "longitude",
                "observed_consumption_liters",
                "expected_consumption_liters",
            )
        )
        return Response(
            {
                "reservoirs": reservoirs,
                "storage_tanks": tanks,
                "pumping_stations": pumps,
                "pipelines": pipelines,
                "active_incidents": incidents,
            }
        )
