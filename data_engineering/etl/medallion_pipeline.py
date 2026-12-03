"""
AquaSense Medallion ETL Pipeline (Bronze -> Silver -> Gold).
Processes raw BronzeMeterReading records into deduplicated, unit-standardized
SilverMeterReading records and aggregates into GoldConsumptionAggregate.
"""

from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import datetime

import pandas as pd
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.infrastructure.models import WaterMeter, WaterSupplyRecord
from apps.intelligence.models import (
    BronzeMeterReading,
    DataQualityResult,
    GoldConsumptionAggregate,
    PipelineExecution,
    SilverMeterReading,
)
from apps.readings.models import MeterReading

UNIT_FACTORS = {"l": 1.0, "liter": 1.0, "liters": 1.0, "kl": 1000.0, "m3": 1000.0, "gal": 3.78541}


def _dedup_hash(meter_serial: str, ts_iso: str, liters: float) -> str:
    return hashlib.sha256(f"{meter_serial}|{ts_iso}|{round(liters, 3)}".encode("utf-8")).hexdigest()


def run_medallion_etl(organization=None, run_mode: str = "incremental") -> PipelineExecution:
    pipe_exec = PipelineExecution.objects.create(
        organization=organization,
        pipeline_name="aquasense_medallion_etl",
        dag_id="aquasense_medallion_etl",
        run_mode=run_mode,
        status=PipelineExecution.Status.SUCCESS,
    )

    # Backfill Bronze from operational MeterReading if none queued
    unprocessed_bronze = BronzeMeterReading.objects.filter(processed_to_silver=False, quarantine_reason="")
    if not unprocessed_bronze.exists():
        readings_qs = MeterReading.objects.select_related("meter", "household")
        if organization:
            readings_qs = readings_qs.filter(household__organization=organization)
        for r in readings_qs[:500]:
            d_hash = _dedup_hash(r.meter.meter_serial, r.reading_timestamp.isoformat(), r.consumption_liters)
            if not SilverMeterReading.objects.filter(dedup_hash=d_hash).exists():
                BronzeMeterReading.objects.create(
                    pipeline_execution=pipe_exec,
                    raw_meter_serial=r.meter.meter_serial,
                    raw_household_account=r.household.account_number,
                    raw_timestamp=r.reading_timestamp.isoformat(),
                    raw_previous_reading=str(r.previous_reading),
                    raw_current_reading=str(r.current_reading),
                    raw_unit="L",
                    source_name=r.data_source,
                    raw_payload={"consumption_liters": r.consumption_liters},
                )
        unprocessed_bronze = BronzeMeterReading.objects.filter(processed_to_silver=False, quarantine_reason="")

    meters = {
        m.meter_serial: m
        for m in WaterMeter.objects.select_related("household", "household__locality", "household__locality__zone")
    }

    bronze_count = unprocessed_bronze.count()
    silver_created = 0
    quarantined = 0
    duplicates = 0
    invalid_ts = 0
    impossible = 0

    affected_localities = set()

    for b in unprocessed_bronze:
        meter = meters.get(b.raw_meter_serial)
        if not meter:
            b.quarantine_reason = "Unmapped meter serial"
            b.save(update_fields=["quarantine_reason"])
            quarantined += 1
            continue

        ts = parse_datetime(b.raw_timestamp)
        if ts is None:
            try:
                ts = pd.to_datetime(b.raw_timestamp, utc=True).to_pydatetime()
            except Exception:
                ts = None
        if ts is None:
            b.quarantine_reason = "Invalid timestamp"
            b.save(update_fields=["quarantine_reason"])
            invalid_ts += 1
            quarantined += 1
            continue
        if timezone.is_naive(ts):
            ts = timezone.make_aware(ts, timezone.utc)

        factor = UNIT_FACTORS.get((b.raw_unit or "l").lower(), 1.0)
        try:
            if "consumption_liters" in b.raw_payload:
                liters = float(b.raw_payload["consumption_liters"])
            else:
                curr = float(b.raw_current_reading) * factor
                prev = float(b.raw_previous_reading or 0.0) * factor
                liters = curr - prev
        except (TypeError, ValueError):
            b.quarantine_reason = "Invalid numeric payload"
            b.save(update_fields=["quarantine_reason"])
            impossible += 1
            quarantined += 1
            continue

        if liters < 0 or liters > 500000:
            b.quarantine_reason = "Out-of-bounds consumption value"
            b.save(update_fields=["quarantine_reason"])
            impossible += 1
            quarantined += 1
            continue

        d_hash = _dedup_hash(meter.meter_serial, ts.isoformat(), liters)
        if SilverMeterReading.objects.filter(dedup_hash=d_hash).exists():
            b.processed_to_silver = True
            b.quarantine_reason = "Duplicate silver record"
            b.save(update_fields=["processed_to_silver", "quarantine_reason"])
            duplicates += 1
            continue

        with transaction.atomic():
            SilverMeterReading.objects.create(
                bronze_record=b,
                meter=meter,
                household=meter.household,
                locality=meter.household.locality,
                zone=meter.household.locality.zone,
                reading_timestamp=ts,
                standardized_consumption_liters=round(liters, 3),
                meter_status=meter.status,
                dedup_hash=d_hash,
                data_source=b.source_name,
            )
            b.processed_to_silver = True
            b.save(update_fields=["processed_to_silver"])
            silver_created += 1
            affected_localities.add((meter.household.locality, ts.date()))

    # Gold Layer Aggregation
    gold_updated = 0
    silver_qs = SilverMeterReading.objects.select_related("locality", "zone", "zone__organization", "household")
    if organization:
        silver_qs = silver_qs.filter(zone__organization=organization)

    grouped = defaultdict(list)
    for s in silver_qs:
        grouped[(s.locality, s.reading_timestamp.date())].append(s)

    supply_lookup = {
        (sr.locality_id, sr.supply_date): sr.distribution_loss_liters
        for sr in WaterSupplyRecord.objects.all()
    }

    for (locality, agg_date), rows in grouped.items():
        total_liters = round(sum(r.standardized_consumption_liters for r in rows), 2)
        hh_ids = {r.household_id for r in rows}
        hh_count = max(len(hh_ids), 1)
        avg_hh = round(total_liters / hh_count, 2)
        peak = round(max(r.standardized_consumption_liters for r in rows), 2)
        loss = round(supply_lookup.get((locality.id, agg_date), total_liters * 0.08), 2)

        GoldConsumptionAggregate.objects.update_or_create(
            locality=locality,
            agg_date=agg_date,
            defaults={
                "organization": locality.zone.organization,
                "zone": locality.zone,
                "active_households": len(hh_ids),
                "total_consumption_liters": total_liters,
                "avg_household_liters": avg_hh,
                "peak_consumption_liters": peak,
                "estimated_loss_liters": loss,
            },
        )
        gold_updated += 1

    total_checked = max(bronze_count, 1)
    quality_score = round(((total_checked - quarantined) / total_checked) * 100.0, 2)

    pipe_exec.bronze_rows = bronze_count
    pipe_exec.silver_rows = silver_created
    pipe_exec.gold_rows = gold_updated
    pipe_exec.quarantined_rows = quarantined
    pipe_exec.completed_at = timezone.now()
    pipe_exec.status = PipelineExecution.Status.PARTIAL if quarantined > 0 else PipelineExecution.Status.SUCCESS
    pipe_exec.save()

    DataQualityResult.objects.create(
        pipeline_execution=pipe_exec,
        total_checked=bronze_count,
        valid_records=silver_created,
        duplicate_count=duplicates,
        invalid_timestamp_count=invalid_ts,
        impossible_reading_count=impossible,
        quality_score_pct=quality_score,
        notes=f"Medallion ETL ({run_mode}): Bronze={bronze_count}, Silver={silver_created}, Gold={gold_updated}",
    )
    return pipe_exec
