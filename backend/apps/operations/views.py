import io
import uuid

import pandas as pd
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Avg, Sum
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import RoleCode, User
from apps.accounts.permissions import RoleRequiredPermission, scope_queryset_for_user
from apps.geography.models import DistributionZone, Locality, Organization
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
from apps.intelligence.models import (
    AnomalyDetectionResult,
    DataQualityResult,
    ForecastResult,
    GoldConsumptionAggregate,
    LeakageIncident,
    PipelineExecution,
)
from apps.operations.audit import record_audit_log
from apps.operations.models import Alert, AuditLog, Complaint, Notification
from apps.operations.serializers import (
    AlertSerializer,
    AuditLogSerializer,
    ComplaintSerializer,
    NotificationSerializer,
)
from apps.readings.models import ConsumptionRecord, IngestionJob


class AlertViewSet(viewsets.ModelViewSet):
    queryset = Alert.objects.select_related("zone", "locality", "assigned_authority").all()
    serializer_class = AlertSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "alerts.view",
        "retrieve": "alerts.view",
        "create": "alerts.manage",
        "update": "alerts.manage",
        "partial_update": "alerts.manage",
        "acknowledge": "alerts.manage",
        "escalate": "alerts.manage",
        "resolve": "alerts.manage",
    }
    filterset_fields = ["severity", "category", "is_acknowledged", "is_resolved", "zone"]
    search_fields = ["alert_code", "location_label", "description"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="zone")

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        alert = self.get_object()
        alert.is_acknowledged = True
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        history = list(alert.escalation_history or [])
        history.append({"event": f"Acknowledged by {request.user.email}", "timestamp": timezone.now().isoformat()})
        alert.escalation_history = history
        alert.save()
        record_audit_log(request.user, "ALERT_ACKNOWLEDGED", "Alert", alert.id, {"alert_code": alert.alert_code}, request=request)
        return Response(AlertSerializer(alert).data)

    @action(detail=True, methods=["post"])
    def escalate(self, request, pk=None):
        alert = self.get_object()
        alert.severity = Alert.Severity.CRITICAL
        history = list(alert.escalation_history or [])
        note = request.data.get("note", "Escalated to Critical by authority")
        history.append({"event": note, "by": request.user.email, "timestamp": timezone.now().isoformat()})
        alert.escalation_history = history
        alert.save()
        if alert.assigned_authority and alert.assigned_authority.email:
            try:
                send_mail(
                    subject=f"[AquaSense CRITICAL] {alert.alert_code}",
                    message=f"{alert.description}\nEscalation note: {note}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[alert.assigned_authority.email],
                    fail_silently=True,
                )
            except Exception:
                pass
        record_audit_log(request.user, "ALERT_ESCALATED", "Alert", alert.id, {"note": note}, request=request)
        return Response(AlertSerializer(alert).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        alert = self.get_object()
        alert.is_resolved = True
        alert.resolved_at = timezone.now()
        history = list(alert.escalation_history or [])
        history.append({"event": f"Resolved by {request.user.email}", "timestamp": timezone.now().isoformat()})
        alert.escalation_history = history
        alert.save()
        record_audit_log(request.user, "ALERT_RESOLVED", "Alert", alert.id, {"alert_code": alert.alert_code}, request=request)
        return Response(AlertSerializer(alert).data)


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [RoleRequiredPermission]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.save(update_fields=["is_read"])
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return Response({"detail": "All notifications marked as read."})


class ComplaintViewSet(viewsets.ModelViewSet):
    queryset = Complaint.objects.select_related("organization", "zone", "locality", "submitted_by", "assigned_to").all()
    serializer_class = ComplaintSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "create": "complaints.submit",
        "update": "complaints.manage",
        "partial_update": "complaints.manage",
        "assign": "complaints.manage",
        "resolve": "complaints.manage",
    }
    allowed_roles = [
        RoleCode.SUPER_ADMIN,
        RoleCode.WATER_AUTHORITY_ADMIN,
        RoleCode.ZONE_MANAGER,
        RoleCode.FIELD_ENGINEER,
        RoleCode.RESIDENT,
        RoleCode.AUDITOR,
    ]
    filterset_fields = ["category", "status", "zone", "locality"]
    search_fields = ["ticket_number", "subject", "description"]

    def get_queryset(self):
        return scope_queryset_for_user(
            super().get_queryset(),
            self.request.user,
            org_field="organization",
            zone_field="zone",
            resident_field="submitted_by",
        )

    def perform_create(self, serializer):
        user = self.request.user
        hh = Household.objects.filter(resident_user=user).first()
        locality = serializer.validated_data.get("locality") or (hh.locality if hh else Locality.objects.first())
        zone = locality.zone
        org = zone.organization
        ticket = f"CMP-{timezone.now().strftime('%m%d')}-{uuid.uuid4().hex[:5].upper()}"
        comp = serializer.save(
            submitted_by=user,
            organization=org,
            zone=zone,
            locality=locality,
            household=hh,
            ticket_number=ticket,
            history=[{"status": "submitted", "by": user.email, "timestamp": timezone.now().isoformat()}],
        )
        record_audit_log(user, "COMPLAINT_SUBMITTED", "Complaint", comp.id, {"ticket": ticket, "category": comp.category}, request=self.request)

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        comp = self.get_object()
        assignee_id = request.data.get("assigned_to")
        if assignee_id:
            comp.assigned_to = User.objects.filter(id=assignee_id).first()
        comp.status = Complaint.Status.ASSIGNED
        hist = list(comp.history or [])
        hist.append({"status": "assigned", "by": request.user.email, "timestamp": timezone.now().isoformat()})
        comp.history = hist
        comp.save()
        return Response(ComplaintSerializer(comp).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        comp = self.get_object()
        comp.status = Complaint.Status.RESOLVED
        comp.investigation_notes = request.data.get("investigation_notes", comp.investigation_notes)
        comp.resolution_notes = request.data.get("resolution_notes", "Issue verified and resolved.")
        hist = list(comp.history or [])
        hist.append({"status": "resolved", "by": request.user.email, "timestamp": timezone.now().isoformat()})
        comp.history = hist
        comp.save()
        Notification.objects.create(
            recipient=comp.submitted_by,
            title=f"Complaint {comp.ticket_number} Resolved",
            message=comp.resolution_notes,
        )
        record_audit_log(request.user, "COMPLAINT_RESOLVED", "Complaint", comp.id, {"ticket": comp.ticket_number}, request=request)
        return Response(ComplaintSerializer(comp).data)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "audit.view"
    filterset_fields = ["actor_role", "action", "resource_type"]
    search_fields = ["actor_email", "action", "resource_type", "resource_id"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization")


class PublicImpactView(APIView):
    """Public unauthenticated endpoint powering WHOlives-inspired impact stats."""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        total_households = Household.objects.filter(is_active=True).count()
        total_consumed_liters = ConsumptionRecord.objects.aggregate(s=Sum("total_liters"))["s"] or 0.0
        leaks_detected = LeakageIncident.objects.count()
        water_saved_liters = MaintenanceRecord.objects.aggregate(s=Sum("water_loss_prevented_liters_day"))["s"] or 0.0
        # Add estimated 30-day savings from resolved leaks
        resolved_leaks = LeakageIncident.objects.filter(investigation_status=LeakageIncident.InvestigationStatus.RESOLVED)
        for inc in resolved_leaks:
            water_saved_liters += max(inc.observed_consumption_liters - inc.expected_consumption_liters, 0.0) * 14
        active_zones = DistributionZone.objects.count()
        return Response(
            {
                "total_households_monitored": total_households,
                "total_water_consumed_liters": round(total_consumed_liters, 2),
                "total_water_consumed_kl": round(total_consumed_liters / 1000.0, 2),
                "potential_leaks_detected": leaks_detected,
                "water_saved_liters": round(water_saved_liters, 2),
                "water_saved_kl": round(water_saved_liters / 1000.0, 2),
                "active_distribution_zones": active_zones,
            }
        )


class DashboardSummaryView(APIView):
    """Returns role-specific KPI cards and charts calculated directly from DB records."""

    def get(self, request):
        user = request.user
        role = user.role_code

        households_qs = scope_queryset_for_user(Household.objects.all(), user, org_field="organization", zone_field="locality__zone", resident_field="resident_user")
        meters_qs = scope_queryset_for_user(WaterMeter.objects.all(), user, org_field="household__organization", zone_field="household__locality__zone", resident_field="household__resident_user")
        consumption_qs = scope_queryset_for_user(ConsumptionRecord.objects.all(), user, org_field="household__organization", zone_field="zone", resident_field="household__resident_user")
        incidents_qs = scope_queryset_for_user(LeakageIncident.objects.all(), user, org_field="organization", zone_field="zone")
        alerts_qs = scope_queryset_for_user(Alert.objects.all(), user, org_field="organization", zone_field="zone")
        supply_qs = scope_queryset_for_user(WaterSupplyRecord.objects.all(), user, org_field="organization", zone_field="zone")
        complaints_qs = scope_queryset_for_user(Complaint.objects.all(), user, org_field="organization", zone_field="zone", resident_field="submitted_by")
        work_orders_qs = scope_queryset_for_user(WorkOrder.objects.all(), user, org_field="organization", zone_field="zone")
        localities_qs = scope_queryset_for_user(Locality.objects.all(), user, org_field="zone__organization", zone_field="zone")
        pipelines_qs = scope_queryset_for_user(Pipeline.objects.all(), user, org_field="organization", zone_field="zone")
        reservoirs_qs = scope_queryset_for_user(Reservoir.objects.all(), user, org_field="organization", zone_field="zone")
        tanks_qs = scope_queryset_for_user(StorageTank.objects.all(), user, org_field="organization", zone_field="locality__zone")
        pumps_qs = scope_queryset_for_user(PumpingStation.objects.all(), user, org_field="organization", zone_field="zone")

        total_consumption = round(consumption_qs.aggregate(s=Sum("total_liters"))["s"] or 0.0, 2)
        total_supplied = round(supply_qs.aggregate(s=Sum("volume_supplied_liters"))["s"] or 0.0, 2)
        total_billed = round(supply_qs.aggregate(s=Sum("volume_billed_consumed_liters"))["s"] or 0.0, 2)
        dist_efficiency = round((total_billed / max(total_supplied, 1.0)) * 100.0, 2) if total_supplied else 0.0

        active_incidents = incidents_qs.exclude(
            investigation_status__in=[LeakageIncident.InvestigationStatus.RESOLVED, LeakageIncident.InvestigationStatus.FALSE_POSITIVE]
        ).count()
        critical_alerts = alerts_qs.filter(severity=Alert.Severity.CRITICAL, is_resolved=False).count()

        if role == RoleCode.SUPER_ADMIN:
            kpis = {
                "total_organizations": Organization.objects.count(),
                "total_households": households_qs.count(),
                "total_water_meters": meters_qs.count(),
                "total_localities": localities_qs.count(),
                "total_consumption_kl": round(total_consumption / 1000.0, 2),
                "active_leakage_incidents": active_incidents,
                "critical_alerts": critical_alerts,
                "latest_pipeline_status": PipelineExecution.objects.first().status if PipelineExecution.objects.exists() else "idle",
            }
        elif role == RoleCode.WATER_AUTHORITY_ADMIN:
            kpis = {
                "total_water_supplied_kl": round(total_supplied / 1000.0, 2),
                "total_consumption_kl": round(total_consumption / 1000.0, 2),
                "distribution_efficiency_pct": dist_efficiency,
                "active_infrastructure": reservoirs_qs.count() + tanks_qs.count() + pumps_qs.count() + pipelines_qs.count(),
                "leakage_incidents": active_incidents,
                "pending_complaints": complaints_qs.exclude(status__in=["resolved", "closed"]).count(),
            }
        elif role == RoleCode.ZONE_MANAGER:
            kpis = {
                "assigned_localities": localities_qs.count(),
                "registered_households": households_qs.count(),
                "active_meters": meters_qs.filter(status="active").count(),
                "total_consumption_kl": round(total_consumption / 1000.0, 2),
                "leakage_incidents": active_incidents,
                "assigned_engineers": User.objects.filter(assigned_zone=user.assigned_zone, role_code=RoleCode.FIELD_ENGINEER).count(),
                "pending_maintenance": work_orders_qs.exclude(status="completed").count(),
            }
        elif role == RoleCode.FIELD_ENGINEER:
            my_incidents = incidents_qs.filter(assigned_engineer=user)
            my_orders = work_orders_qs.filter(assigned_to=user)
            kpis = {
                "assigned_incidents": my_incidents.exclude(investigation_status="resolved").count(),
                "pending_inspections": my_orders.exclude(status="completed").count(),
                "critical_alerts": critical_alerts,
                "pipelines_monitored": pipelines_qs.count(),
                "completed_inspections": PipelineInspection.objects.filter(inspector=user).count(),
            }
        elif role == RoleCode.FIELD_TECHNICIAN:
            my_orders = work_orders_qs.filter(assigned_to=user)
            kpis = {
                "assigned_tasks": my_orders.exclude(status="completed").count(),
                "pending_meter_readings": meters_qs.filter(status="active").count(),
                "faulty_meters": meters_qs.filter(status="faulty").count(),
                "completed_work_orders": my_orders.filter(status="completed").count(),
            }
        elif role == RoleCode.DATA_ANALYST:
            latest_dq = DataQualityResult.objects.first()
            kpis = {
                "ingestion_jobs": IngestionJob.objects.count(),
                "data_quality_score_pct": latest_dq.quality_score_pct if latest_dq else 100.0,
                "missing_records": latest_dq.missing_value_count if latest_dq else 0,
                "duplicate_records": latest_dq.duplicate_count if latest_dq else 0,
                "pipeline_runs": PipelineExecution.objects.count(),
                "anomalies_flagged": AnomalyDetectionResult.objects.filter(is_anomaly=True).count(),
                "active_forecasts": ForecastResult.objects.count(),
            }
        elif role == RoleCode.RESIDENT:
            hh = households_qs.first()
            meter = meters_qs.first()
            est_bill = round(float(consumption_qs.aggregate(s=Sum("estimated_bill_amount"))["s"] or 0.0), 2)
            kpis = {
                "household_account": hh.account_number if hh else "Not Linked",
                "current_meter_reading": round(meter.last_reading_value, 2) if meter else 0.0,
                "total_consumption_liters": total_consumption,
                "estimated_water_bill": est_bill,
                "supply_schedule": hh.locality.supply_window_description if hh else "06:00–09:00 & 17:00–20:00",
                "open_complaints": complaints_qs.exclude(status__in=["resolved", "closed"]).count(),
                "unread_notifications": Notification.objects.filter(recipient=user, is_read=False).count(),
            }
        else:  # Auditor
            latest_dq = DataQualityResult.objects.first()
            kpis = {
                "audit_events": AuditLog.objects.count(),
                "distribution_efficiency_pct": dist_efficiency,
                "maintenance_records": MaintenanceRecord.objects.count(),
                "pipeline_executions": PipelineExecution.objects.count(),
                "data_quality_score_pct": latest_dq.quality_score_pct if latest_dq else 100.0,
                "open_incidents": active_incidents,
            }

        recent_trends = list(
            consumption_qs.values("period_date")
            .annotate(total_liters=Sum("total_liters"), wastage_liters=Sum("wastage_indicator_liters"))
            .order_by("-period_date")[:14]
        )
        recent_trends.reverse()

        return Response(
            {
                "role": role,
                "kpis": kpis,
                "consumption_trend": recent_trends,
            }
        )


class ReportExportView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "reports.export"

    def get(self, request):
        report_type = request.query_params.get("type", "locality_consumption")
        fmt = request.query_params.get("format", "csv").lower()
        user = request.user

        if report_type == "household_consumption":
            qs = scope_queryset_for_user(ConsumptionRecord.objects.select_related("household", "locality", "zone"), user, org_field="household__organization", zone_field="zone")
            rows = list(qs.values("household__account_number", "locality__name", "zone__name", "period_date", "total_liters", "wastage_indicator_liters", "estimated_bill_amount")[:1000])
        elif report_type == "leakage_incidents":
            qs = scope_queryset_for_user(LeakageIncident.objects.select_related("zone", "locality", "meter"), user, org_field="organization", zone_field="zone")
            rows = list(qs.values("incident_code", "zone__name", "locality__name", "meter__meter_serial", "risk_classification", "investigation_status", "is_confirmed_physical_leak", "observed_consumption_liters", "expected_consumption_liters", "detected_at")[:1000])
        elif report_type == "water_distribution":
            qs = scope_queryset_for_user(WaterSupplyRecord.objects.select_related("zone", "locality"), user, org_field="organization", zone_field="zone")
            rows = list(qs.values("zone__name", "locality__name", "supply_date", "volume_supplied_liters", "volume_billed_consumed_liters", "distribution_loss_liters", "efficiency_pct")[:1000])
        elif report_type == "demand_forecasting":
            qs = scope_queryset_for_user(ForecastResult.objects.select_related("zone"), user, org_field="organization", zone_field="zone")
            rows = list(qs.values("zone__name", "horizon", "target_date", "predicted_consumption_liters", "historical_baseline_liters", "mae", "rmse", "r2_score", "model_name", "model_version")[:1000])
        elif report_type == "pipeline_performance":
            qs = scope_queryset_for_user(PipelineExecution.objects.all(), user, org_field="organization")
            rows = list(qs.values("pipeline_name", "dag_id", "run_mode", "bronze_rows", "silver_rows", "gold_rows", "quarantined_rows", "status", "started_at")[:500])
        elif report_type == "data_quality":
            qs = scope_queryset_for_user(DataQualityResult.objects.select_related("pipeline_execution"), user, org_field="pipeline_execution__organization")
            rows = list(qs.values("pipeline_execution__pipeline_name", "checked_at", "total_checked", "valid_records", "missing_value_count", "duplicate_count", "invalid_timestamp_count", "impossible_reading_count", "quality_score_pct")[:500])
        elif report_type == "data_ingestion":
            qs = scope_queryset_for_user(IngestionJob.objects.all(), user, org_field="organization")
            rows = list(qs.values("job_code", "source_format", "file_name", "total_records", "accepted_records", "duplicate_records", "rejected_records", "status", "started_at")[:500])
        elif report_type == "maintenance":
            qs = scope_queryset_for_user(MaintenanceRecord.objects.select_related("pipeline", "performed_by"), user, org_field="pipeline__organization", zone_field="pipeline__zone")
            rows = list(qs.values("pipeline__code", "activity_type", "performed_by__email", "cost_estimate", "water_loss_prevented_liters_day", "performed_at", "summary")[:500])
        else:  # locality_consumption
            qs = scope_queryset_for_user(GoldConsumptionAggregate.objects.select_related("zone", "locality"), user, org_field="organization", zone_field="zone")
            rows = list(qs.values("zone__name", "locality__name", "agg_date", "active_households", "total_consumption_liters", "avg_household_liters", "peak_consumption_liters", "estimated_loss_liters")[:1000])

        df = pd.DataFrame(rows)
        for col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = df[col].astype(str)

        record_audit_log(user, "REPORT_EXPORTED", "Report", report_type, {"format": fmt, "rows": len(rows)}, request=request)

        if fmt == "xlsx":
            buf = io.BytesIO()
            df.to_excel(buf, index=False, engine="openpyxl")
            resp = HttpResponse(
                buf.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp["Content-Disposition"] = f'attachment; filename="aquasense_{report_type}.xlsx"'
            return resp

        resp = HttpResponse(df.to_csv(index=False), content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="aquasense_{report_type}.csv"'
        return resp
