from collections import defaultdict
from datetime import timedelta

from django.db.models import Avg, Sum
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import RoleCode, User
from apps.accounts.permissions import RoleRequiredPermission, scope_queryset_for_user
from apps.infrastructure.models import WaterSupplyRecord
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
from apps.intelligence.serializers import (
    AnomalyDetectionResultSerializer,
    BronzeMeterReadingSerializer,
    DataQualityResultSerializer,
    ForecastResultSerializer,
    GoldConsumptionAggregateSerializer,
    LeakageIncidentSerializer,
    PipelineExecutionSerializer,
    SilverMeterReadingSerializer,
)
from apps.operations.audit import record_audit_log
from apps.readings.models import ConsumptionRecord
from data_engineering.etl.medallion_pipeline import run_medallion_etl
from data_science.anomaly_detection.isolation_forest_detector import run_isolation_forest_scan
from data_science.forecasting.demand_forecaster import generate_demand_forecasts


class PipelineExecutionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PipelineExecution.objects.all()
    serializer_class = PipelineExecutionSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "pipelines.view"

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization")


class DataQualityResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DataQualityResult.objects.select_related("pipeline_execution").all()
    serializer_class = DataQualityResultSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "pipelines.view"

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="pipeline_execution__organization")


class BronzeLayerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BronzeMeterReading.objects.all()[:200]
    serializer_class = BronzeMeterReadingSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "pipelines.view"


class SilverLayerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SilverMeterReading.objects.select_related("meter", "locality", "zone").all()
    serializer_class = SilverMeterReadingSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "pipelines.view"

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="zone__organization", zone_field="zone")


class GoldAggregateViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = GoldConsumptionAggregate.objects.select_related("zone", "locality").all()
    serializer_class = GoldConsumptionAggregateSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "analytics.view"
    filterset_fields = ["zone", "locality", "agg_date"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")


class LeakageIncidentViewSet(viewsets.ModelViewSet):
    queryset = LeakageIncident.objects.select_related("zone", "locality", "meter", "pipeline", "assigned_engineer").all()
    serializer_class = LeakageIncidentSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "incidents.view",
        "retrieve": "incidents.view",
        "create": "incidents.investigate",
        "update": "incidents.investigate",
        "partial_update": "incidents.investigate",
        "assign": "incidents.investigate",
        "resolve": "incidents.investigate",
    }
    filterset_fields = ["zone", "locality", "risk_classification", "investigation_status", "is_confirmed_physical_leak"]
    search_fields = ["incident_code", "meter__meter_serial", "locality__name"]

    def get_queryset(self):
        qs = scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")
        if self.request.user.role_code == RoleCode.FIELD_ENGINEER:
            return qs.filter(assigned_engineer=self.request.user)
        return qs

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        incident = self.get_object()
        eng_id = request.data.get("engineer_id")
        if eng_id:
            engineer = User.objects.filter(id=eng_id, role_code=RoleCode.FIELD_ENGINEER).first()
            if not engineer:
                return Response({"detail": "Field engineer not found."}, status=status.HTTP_404_NOT_FOUND)
            incident.assigned_engineer = engineer
        incident.investigation_status = LeakageIncident.InvestigationStatus.ASSIGNED
        incident.save()
        record_audit_log(request.user, "LEAK_INCIDENT_ASSIGNED", "LeakageIncident", incident.id, {"incident_code": incident.incident_code}, request=request)
        return Response(LeakageIncidentSerializer(incident).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        incident = self.get_object()
        confirmed = bool(request.data.get("is_confirmed_physical_leak", True))
        incident.is_confirmed_physical_leak = confirmed
        incident.investigation_status = (
            LeakageIncident.InvestigationStatus.RESOLVED
            if confirmed
            else LeakageIncident.InvestigationStatus.FALSE_POSITIVE
        )
        incident.resolution_details = request.data.get("resolution_details", "Verified and closed by engineer.")
        incident.resolved_at = timezone.now()
        incident.save()
        record_audit_log(
            request.user,
            "LEAK_INCIDENT_RESOLVED",
            "LeakageIncident",
            incident.id,
            {"confirmed_physical_leak": confirmed},
            request=request,
        )
        return Response(LeakageIncidentSerializer(incident).data)


class AnomalyDetectionResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AnomalyDetectionResult.objects.select_related("meter", "incident").all()
    serializer_class = AnomalyDetectionResultSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "incidents.view"
    filterset_fields = ["is_anomaly", "meter"]

    def get_queryset(self):
        return scope_queryset_for_user(
            super().get_queryset(),
            self.request.user,
            org_field="meter__household__organization",
            zone_field="meter__household__locality__zone",
        )


class ForecastResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ForecastResult.objects.select_related("zone", "locality").all()
    serializer_class = ForecastResultSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "analytics.view"
    filterset_fields = ["zone", "horizon"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")


class TriggerETLView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "pipelines.run"

    def post(self, request):
        org = None if request.user.role_code == RoleCode.SUPER_ADMIN else request.user.organization
        exec_rec = run_medallion_etl(organization=org, run_mode=request.data.get("run_mode", "manual"))
        record_audit_log(request.user, "ETL_PIPELINE_RUN", "PipelineExecution", exec_rec.id, {"silver_rows": exec_rec.silver_rows}, request=request)
        return Response(PipelineExecutionSerializer(exec_rec).data, status=status.HTTP_201_CREATED)


class TriggerAnomalyDetectionView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "pipelines.run"

    def post(self, request):
        org = None if request.user.role_code == RoleCode.SUPER_ADMIN else request.user.organization
        result = run_isolation_forest_scan(organization=org)
        record_audit_log(request.user, "ANOMALY_SCAN_RUN", "AnomalyDetectionResult", "", result, request=request)
        return Response(result, status=status.HTTP_200_OK)


class TriggerForecastView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "pipelines.run"

    def post(self, request):
        org = None if request.user.role_code == RoleCode.SUPER_ADMIN else request.user.organization
        result = generate_demand_forecasts(organization=org)
        record_audit_log(request.user, "FORECAST_MODEL_RUN", "ForecastResult", "", result, request=request)
        return Response(result, status=status.HTTP_200_OK)


class ConsumptionAnalyticsView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.view"

    def get(self, request):
        granularity = request.query_params.get("granularity", "daily")
        zone_id = request.query_params.get("zone")
        locality_id = request.query_params.get("locality")
        days = int(request.query_params.get("days", 30))
        since = timezone.now().date() - timedelta(days=days)

        qs = scope_queryset_for_user(
            ConsumptionRecord.objects.select_related("locality", "zone", "household").filter(period_date__gte=since),
            request.user,
            org_field="household__organization",
            zone_field="zone",
            resident_field="household__resident_user",
        )
        if zone_id:
            qs = qs.filter(zone_id=zone_id)
        if locality_id:
            qs = qs.filter(locality_id=locality_id)

        buckets = defaultdict(lambda: {"total_liters": 0.0, "wastage_liters": 0.0, "peak_liters": 0.0, "count": 0})
        locality_totals = defaultdict(float)

        for r in qs:
            d = r.period_date
            if granularity == "weekly":
                iso = d.isocalendar()
                key = f"{iso.year}-W{iso.week:02d}"
            elif granularity == "monthly":
                key = d.strftime("%Y-%m")
            elif granularity == "yearly":
                key = d.strftime("%Y")
            else:
                key = d.isoformat()

            buckets[key]["total_liters"] += r.total_liters
            buckets[key]["wastage_liters"] += r.wastage_indicator_liters
            buckets[key]["peak_liters"] = max(buckets[key]["peak_liters"], r.peak_hour_liters)
            buckets[key]["count"] += 1
            locality_totals[r.locality.name] += r.total_liters

        series = [
            {
                "period": k,
                "total_liters": round(v["total_liters"], 2),
                "wastage_liters": round(v["wastage_liters"], 2),
                "avg_liters": round(v["total_liters"] / max(v["count"], 1), 2),
                "peak_liters": round(v["peak_liters"], 2),
            }
            for k, v in sorted(buckets.items())
        ]

        by_locality = [
            {"locality": name, "total_liters": round(val, 2)}
            for name, val in sorted(locality_totals.items(), key=lambda x: x[1], reverse=True)
        ]

        agg = qs.aggregate(total=Sum("total_liters"), avg=Avg("total_liters"), wastage=Sum("wastage_indicator_liters"))
        return Response(
            {
                "granularity": granularity,
                "summary": {
                    "total_consumption_liters": round(agg["total"] or 0.0, 2),
                    "average_daily_record_liters": round(agg["avg"] or 0.0, 2),
                    "wastage_indicator_liters": round(agg["wastage"] or 0.0, 2),
                },
                "series": series,
                "by_locality": by_locality,
            }
        )


class DistributionEfficiencyView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "infrastructure.view"

    def get(self, request):
        qs = scope_queryset_for_user(
            WaterSupplyRecord.objects.select_related("zone", "locality"),
            request.user,
            org_field="organization",
            zone_field="zone",
        )
        zone_stats = defaultdict(lambda: {"supplied": 0.0, "consumed": 0.0, "loss": 0.0, "days": 0})
        for sr in qs[:300]:
            zname = sr.zone.name
            zone_stats[zname]["supplied"] += sr.volume_supplied_liters
            zone_stats[zname]["consumed"] += sr.volume_billed_consumed_liters
            zone_stats[zname]["loss"] += sr.distribution_loss_liters
            zone_stats[zname]["days"] += 1

        breakdown = []
        for zname, vals in zone_stats.items():
            eff = round((vals["consumed"] / max(vals["supplied"], 1.0)) * 100.0, 2)
            breakdown.append(
                {
                    "zone": zname,
                    "supplied_liters": round(vals["supplied"], 2),
                    "consumed_liters": round(vals["consumed"], 2),
                    "loss_liters": round(vals["loss"], 2),
                    "efficiency_pct": eff,
                }
            )
        return Response({"zones": breakdown})
