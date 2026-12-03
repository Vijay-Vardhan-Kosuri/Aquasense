import hashlib
import io
import uuid
from datetime import datetime

import pandas as pd
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.infrastructure.models import WaterMeter
from apps.intelligence.models import BronzeMeterReading, DataQualityResult, PipelineExecution
from apps.readings.models import ConsumptionRecord, DataSource, IngestionJob, MeterReading


UNIT_TO_LITERS = {
    "l": 1.0,
    "liter": 1.0,
    "liters": 1.0,
    "kl": 1000.0,
    "m3": 1000.0,
    "cubic_meter": 1000.0,
    "gal": 3.78541,
}


def compute_idempotency_key(meter_serial: str, timestamp_iso: str, current_reading: float) -> str:
    raw = f"{meter_serial.strip()}|{timestamp_iso}|{round(float(current_reading), 3)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:48]


def _parse_ts(raw_ts):
    if isinstance(raw_ts, datetime):
        dt = raw_ts
    else:
        dt = parse_datetime(str(raw_ts).strip())
        if dt is None:
            try:
                dt = pd.to_datetime(raw_ts, utc=True).to_pydatetime()
            except Exception:
                return None
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.utc)
    return dt


def ingest_reading_batch(rows: list[dict], organization, user=None, source_format="rest_api", file_name=""):
    """
    Idempotent multi-source ingestion writing raw rows to Bronze layer,
    validating into operational MeterReading + Silver/Gold layers,
    and recording IngestionJob + DataQualityResult metrics.
    """
    job_code = f"ING-{timezone.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"
    data_source, _ = DataSource.objects.get_or_create(
        organization=organization,
        source_type=source_format if source_format in dict(DataSource.SourceType.choices) else DataSource.SourceType.REST_API,
        defaults={
            "name": f"{organization.code} {source_format.upper()} Source",
            "is_simulated": source_format == DataSource.SourceType.SIMULATED_IOT,
        },
    )

    job = IngestionJob.objects.create(
        organization=organization,
        data_source=data_source,
        triggered_by=user,
        job_code=job_code,
        source_format=source_format,
        file_name=file_name,
        total_records=len(rows),
        status=IngestionJob.JobStatus.RUNNING,
    )

    pipe_exec = PipelineExecution.objects.create(
        organization=organization,
        pipeline_name=f"ingest_{source_format}",
        dag_id="aquasense_medallion_etl",
        run_mode="incremental",
        bronze_rows=len(rows),
        status=PipelineExecution.Status.SUCCESS,
    )

    accepted = 0
    duplicates = 0
    rejected = 0
    missing_cnt = 0
    invalid_ts_cnt = 0
    impossible_cnt = 0
    errors = []

    meters_map = {
        m.meter_serial: m
        for m in WaterMeter.objects.select_related("household", "household__locality", "household__locality__zone")
        .filter(household__organization=organization)
    }

    for idx, row in enumerate(rows, start=1):
        meter_serial = str(row.get("meter_serial") or row.get("meter_id") or "").strip()
        raw_ts = row.get("reading_timestamp") or row.get("timestamp") or ""
        raw_prev = row.get("previous_reading")
        raw_curr = row.get("current_reading")
        unit = str(row.get("unit") or "L").strip().lower()
        multiplier = UNIT_TO_LITERS.get(unit, 1.0)
        meter_status = str(row.get("meter_status") or "active").strip().lower()

        bronze = BronzeMeterReading.objects.create(
            pipeline_execution=pipe_exec,
            raw_meter_serial=meter_serial or "MISSING",
            raw_household_account=str(row.get("household_account") or ""),
            raw_timestamp=str(raw_ts),
            raw_previous_reading=str(raw_prev if raw_prev is not None else ""),
            raw_current_reading=str(raw_curr if raw_curr is not None else ""),
            raw_unit=unit or "L",
            source_name=source_format,
            raw_payload={k: str(v) for k, v in row.items()},
        )

        if not meter_serial or raw_curr in (None, "", "nan"):
            missing_cnt += 1
            rejected += 1
            bronze.quarantine_reason = "Missing meter_serial or current_reading"
            bronze.save(update_fields=["quarantine_reason"])
            errors.append(f"Row {idx}: {bronze.quarantine_reason}")
            continue

        meter = meters_map.get(meter_serial)
        if not meter:
            rejected += 1
            bronze.quarantine_reason = f"Unknown meter_serial '{meter_serial}' for organization"
            bronze.save(update_fields=["quarantine_reason"])
            errors.append(f"Row {idx}: {bronze.quarantine_reason}")
            continue

        ts = _parse_ts(raw_ts)
        if ts is None or ts > timezone.now() + timezone.timedelta(days=1):
            invalid_ts_cnt += 1
            rejected += 1
            bronze.quarantine_reason = "Invalid or future timestamp"
            bronze.save(update_fields=["quarantine_reason"])
            errors.append(f"Row {idx}: {bronze.quarantine_reason}")
            continue

        try:
            curr_val = float(raw_curr) * multiplier
            prev_val = float(raw_prev) * multiplier if raw_prev not in (None, "", "nan") else float(meter.last_reading_value)
        except (TypeError, ValueError):
            impossible_cnt += 1
            rejected += 1
            bronze.quarantine_reason = "Non-numeric meter reading"
            bronze.save(update_fields=["quarantine_reason"])
            errors.append(f"Row {idx}: {bronze.quarantine_reason}")
            continue

        if curr_val < 0 or prev_val < 0 or curr_val < prev_val or (curr_val - prev_val) > 500000:
            impossible_cnt += 1
            rejected += 1
            bronze.quarantine_reason = "Impossible reading (negative, rollback, or >500kL spike)"
            bronze.save(update_fields=["quarantine_reason"])
            errors.append(f"Row {idx}: {bronze.quarantine_reason}")
            continue

        idem_key = compute_idempotency_key(meter_serial, ts.isoformat(), curr_val)
        if MeterReading.objects.filter(idempotency_key=idem_key).exists():
            duplicates += 1
            bronze.quarantine_reason = "Duplicate idempotent reading ignored"
            bronze.save(update_fields=["quarantine_reason"])
            continue

        consumption = round(curr_val - prev_val, 3)

        with transaction.atomic():
            MeterReading.objects.create(
                meter=meter,
                household=meter.household,
                zone=meter.household.locality.zone,
                ingestion_job=job,
                reading_timestamp=ts,
                previous_reading=prev_val,
                current_reading=curr_val,
                consumption_liters=consumption,
                meter_status=meter_status,
                data_source=source_format,
                idempotency_key=idem_key,
                is_validated=True,
            )
            if meter.last_reading_at is None or ts >= meter.last_reading_at:
                meter.last_reading_value = curr_val
                meter.last_reading_at = ts
                meter.save(update_fields=["last_reading_value", "last_reading_at"])

            # Update daily operational consumption record
            period_date = ts.date()
            rec, created = ConsumptionRecord.objects.get_or_create(
                household=meter.household,
                period_date=period_date,
                defaults={
                    "locality": meter.household.locality,
                    "zone": meter.household.locality.zone,
                    "total_liters": consumption,
                    "peak_hour_liters": round(consumption * 0.28, 2),
                    "baseline_expected_liters": float(meter.household.occupants_count * 145),
                    "wastage_indicator_liters": max(0.0, round(consumption - meter.household.occupants_count * 145, 2)),
                    "estimated_bill_amount": round((consumption / 1000.0) * float(meter.household.monthly_tariff_per_kl), 2),
                },
            )
            if not created:
                rec.total_liters = round(rec.total_liters + consumption, 2)
                rec.peak_hour_liters = max(rec.peak_hour_liters, round(consumption * 0.28, 2))
                rec.wastage_indicator_liters = max(0.0, round(rec.total_liters - rec.baseline_expected_liters, 2))
                rec.estimated_bill_amount = round((rec.total_liters / 1000.0) * float(meter.household.monthly_tariff_per_kl), 2)
                rec.save()

            accepted += 1

    total = max(len(rows), 1)
    quality_score = round((accepted / total) * 100.0, 2)
    job.accepted_records = accepted
    job.duplicate_records = duplicates
    job.rejected_records = rejected
    job.finished_at = timezone.now()
    job.error_summary = "\n".join(errors[:20])
    job.status = (
        IngestionJob.JobStatus.FAILED
        if accepted == 0 and rejected > 0
        else (IngestionJob.JobStatus.PARTIAL if (rejected > 0 or duplicates > 0) else IngestionJob.JobStatus.COMPLETED)
    )
    job.save()

    pipe_exec.silver_rows = accepted
    pipe_exec.quarantined_rows = rejected + duplicates
    pipe_exec.completed_at = timezone.now()
    pipe_exec.status = PipelineExecution.Status.PARTIAL if rejected > 0 else PipelineExecution.Status.SUCCESS
    pipe_exec.save()

    DataQualityResult.objects.create(
        pipeline_execution=pipe_exec,
        total_checked=len(rows),
        valid_records=accepted,
        missing_value_count=missing_cnt,
        duplicate_count=duplicates,
        invalid_timestamp_count=invalid_ts_cnt,
        impossible_reading_count=impossible_cnt,
        quality_score_pct=quality_score,
        notes=f"Source: {source_format}, Job: {job.job_code}",
    )

    return job


def parse_uploaded_file_to_rows(file_obj) -> tuple[list[dict], str]:
    filename = file_obj.name.lower()
    raw_bytes = file_obj.read()
    if filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(raw_bytes))
        fmt = "csv_upload"
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):
        df = pd.read_excel(io.BytesIO(raw_bytes))
        fmt = "excel_upload"
    else:
        raise ValueError("Unsupported file format. Please upload .csv or .xlsx files.")

    df = df.where(pd.notnull(df), None)
    return df.to_dict(orient="records"), fmt
