import io
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APIClient

from apps.geography.models import Organization
from apps.infrastructure.models import WaterMeter
from apps.intelligence.models import BronzeMeterReading, GoldConsumptionAggregate, SilverMeterReading
from apps.readings.services import ingest_reading_batch
from data_engineering.etl.medallion_pipeline import run_medallion_etl


@pytest.mark.django_db
def test_idempotent_ingestion_and_impossible_reading_quarantine(db):
    call_command("bootstrap_aquasense", "--with-demo-data")
    org = Organization.objects.get(code="MJB")
    meter = WaterMeter.objects.filter(household__organization=org).first()
    ts = timezone.now().isoformat()
    prev_val = meter.last_reading_value

    rows = [
        {"meter_serial": meter.meter_serial, "reading_timestamp": ts, "previous_reading": prev_val, "current_reading": prev_val + 310.0, "unit": "L"},
        {"meter_serial": meter.meter_serial, "reading_timestamp": ts, "previous_reading": prev_val, "current_reading": prev_val + 310.0, "unit": "L"},
        {"meter_serial": meter.meter_serial, "reading_timestamp": ts, "previous_reading": prev_val, "current_reading": prev_val - 50.0, "unit": "L"},
    ]
    job = ingest_reading_batch(rows, org, source_format="rest_api")
    assert job.accepted_records == 1
    assert job.duplicate_records == 1
    assert job.rejected_records == 1

    exec_rec = run_medallion_etl(organization=org, run_mode="test_batch")
    assert exec_rec.status in ("success", "partial")
    assert BronzeMeterReading.objects.exists()
    assert SilverMeterReading.objects.exists()
    assert GoldConsumptionAggregate.objects.exists()


@pytest.mark.django_db
def test_csv_upload_endpoint(db):
    call_command("bootstrap_aquasense", "--with-demo-data")
    client = APIClient()
    login_res = client.post(
        "/api/v1/auth/login/",
        {"email": "analyst@aquasense.org", "password": "AquaDemo@2026!"},
        format="json",
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
    meter = WaterMeter.objects.first()
    ts = timezone.now().isoformat()
    csv_body = f"meter_serial,reading_timestamp,previous_reading,current_reading,unit\n{meter.meter_serial},{ts},{meter.last_reading_value},{meter.last_reading_value + 250},L\n"
    upload = SimpleUploadedFile("batch.csv", csv_body.encode("utf-8"), content_type="text/csv")
    res = client.post("/api/v1/readings/upload/", {"file": upload}, format="multipart")
    assert res.status_code == 201
    assert res.data["accepted_records"] == 1
