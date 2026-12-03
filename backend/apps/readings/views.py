import io
import random
import pandas as pd
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import RoleRequiredPermission, scope_queryset_for_user
from apps.geography.models import Organization
from apps.infrastructure.models import WaterMeter
from apps.operations.audit import record_audit_log
from apps.readings.models import ConsumptionRecord, DataSource, IngestionJob, MeterReading
from apps.readings.serializers import (
    ConsumptionRecordSerializer,
    DataSourceSerializer,
    IngestionJobSerializer,
    MeterReadingSerializer,
)
from apps.readings.services import ingest_reading_batch, parse_uploaded_file_to_rows


class DataSourceViewSet(viewsets.ModelViewSet):
    queryset = DataSource.objects.select_related("organization").all()
    serializer_class = DataSourceSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "readings.view",
        "retrieve": "readings.view",
        "create": "readings.ingest",
        "update": "readings.ingest",
        "partial_update": "readings.ingest",
    }

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization")


class IngestionJobViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = IngestionJob.objects.select_related("organization", "data_source", "triggered_by").all()
    serializer_class = IngestionJobSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.view"
    filterset_fields = ["organization", "source_format", "status"]
    search_fields = ["job_code", "file_name"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization")


class MeterReadingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MeterReading.objects.select_related("meter", "household", "household__locality", "zone").all()
    serializer_class = MeterReadingSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.view"
    filterset_fields = ["meter", "zone", "data_source", "meter_status"]
    search_fields = ["meter__meter_serial", "household__account_number"]

    def get_queryset(self):
        return scope_queryset_for_user(
            super().get_queryset(),
            self.request.user,
            org_field="household__organization",
            zone_field="zone",
            resident_field="household__resident_user",
        )


class ConsumptionRecordViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ConsumptionRecord.objects.select_related("household", "locality", "zone").all()
    serializer_class = ConsumptionRecordSerializer
    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.view"
    filterset_fields = ["household", "locality", "zone", "period_date"]

    def get_queryset(self):
        return scope_queryset_for_user(
            super().get_queryset(),
            self.request.user,
            org_field="household__organization",
            zone_field="zone",
            resident_field="household__resident_user",
        )


class ManualAndApiIngestionView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.ingest"

    def post(self, request):
        rows = request.data.get("readings")
        if rows is None:
            rows = [request.data]
        if not isinstance(rows, list) or not rows:
            return Response({"detail": "Provide a reading object or non-empty 'readings' array."}, status=status.HTTP_400_BAD_REQUEST)

        org = request.user.organization or Organization.objects.first()
        if not org:
            return Response({"detail": "No organization configured."}, status=status.HTTP_400_BAD_REQUEST)

        source_fmt = request.data.get("source_format", "manual" if len(rows) == 1 else "rest_api")
        job = ingest_reading_batch(rows, org, user=request.user, source_format=source_fmt)
        record_audit_log(request.user, "READINGS_INGESTED", "IngestionJob", job.id, {"accepted": job.accepted_records, "source": source_fmt}, request=request)
        return Response(IngestionJobSerializer(job).data, status=status.HTTP_201_CREATED)


class FileUploadIngestionView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.ingest"
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "Upload a .csv or .xlsx file in 'file' field."}, status=status.HTTP_400_BAD_REQUEST)
        org = request.user.organization or Organization.objects.first()
        if not org:
            return Response({"detail": "No organization configured."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            rows, fmt = parse_uploaded_file_to_rows(upload)
        except Exception as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        job = ingest_reading_batch(rows, org, user=request.user, source_format=fmt, file_name=upload.name)
        record_audit_log(request.user, "FILE_READINGS_INGESTED", "IngestionJob", job.id, {"file": upload.name, "accepted": job.accepted_records}, request=request)
        return Response(IngestionJobSerializer(job).data, status=status.HTTP_201_CREATED)


class SimulatedIoTGeneratorView(APIView):
    """Generates clearly labeled simulated IoT meter readings for demo/testing."""

    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.ingest"

    def post(self, request):
        count = min(int(request.data.get("count", 15)), 100)
        inject_anomaly = bool(request.data.get("inject_anomaly", False))
        org = request.user.organization or Organization.objects.first()
        meters = list(
            WaterMeter.objects.select_related("household")
            .filter(household__organization=org, status=WaterMeter.MeterStatus.ACTIVE)[:count]
        )
        if not meters:
            return Response({"detail": "No active meters available for simulation."}, status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        rows = []
        for idx, meter in enumerate(meters):
            base_increment = random.uniform(220, 680)
            if inject_anomaly and idx == 0:
                base_increment = random.uniform(2800, 4200)
            rows.append(
                {
                    "meter_serial": meter.meter_serial,
                    "household_account": meter.household.account_number,
                    "reading_timestamp": (now + timezone.timedelta(seconds=idx)).isoformat(),
                    "previous_reading": meter.last_reading_value,
                    "current_reading": round(meter.last_reading_value + base_increment, 2),
                    "unit": "L",
                    "meter_status": meter.status,
                    "is_simulated_stream": True,
                }
            )
        job = ingest_reading_batch(rows, org, user=request.user, source_format="simulated_iot", file_name="simulated_iot_stream")
        record_audit_log(request.user, "SIMULATED_IOT_RUN", "IngestionJob", job.id, {"accepted": job.accepted_records, "inject_anomaly": inject_anomaly}, request=request)
        return Response(
            {
                "note": "Simulated IoT stream clearly tagged as demo data (not physical hardware).",
                "job": IngestionJobSerializer(job).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ReadingTemplateDownloadView(APIView):
    permission_classes = [RoleRequiredPermission]
    required_permission = "readings.view"

    def get(self, request):
        fmt = request.query_params.get("format", "csv").lower()
        sample_meters = list(WaterMeter.objects.values_list("meter_serial", "last_reading_value")[:3])
        now_iso = timezone.now().replace(microsecond=0).isoformat()
        sample_rows = [
            {
                "meter_serial": m[0],
                "reading_timestamp": now_iso,
                "previous_reading": m[1],
                "current_reading": round(m[1] + 420.0, 2),
                "unit": "L",
                "meter_status": "active",
            }
            for m in (sample_meters or [("MTR-HYD-001", 12500.0)])
        ]
        df = pd.DataFrame(sample_rows)
        if fmt == "xlsx":
            buf = io.BytesIO()
            df.to_excel(buf, index=False, engine="openpyxl")
            resp = HttpResponse(
                buf.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp["Content-Disposition"] = 'attachment; filename="aquasense_readings_template.xlsx"'
            return resp

        resp = HttpResponse(df.to_csv(index=False), content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="aquasense_readings_template.csv"'
        return resp
