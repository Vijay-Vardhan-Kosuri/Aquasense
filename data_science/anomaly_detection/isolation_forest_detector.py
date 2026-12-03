"""
AquaSense Leakage & Anomaly Detection Engine powered by Scikit-Learn Isolation Forest.
Detects:
  - Sudden consumption spikes
  - Abnormally high household usage relative to occupancy baseline
  - Unexpected continuous flow in vacant properties
  - Upstream vs downstream pipeline pressure/flow mismatches
"""

from __future__ import annotations

import uuid
import numpy as np
from django.utils import timezone
from sklearn.ensemble import IsolationForest

from apps.accounts.models import RoleCode, User
from apps.infrastructure.models import Pipeline, WaterMeter
from apps.intelligence.models import AnomalyDetectionResult, LeakageIncident
from apps.operations.models import Alert, Notification
from apps.readings.models import ConsumptionRecord


def _classify_risk(observed: float, expected: float, anomaly_score: float, is_vacant: bool = False) -> str:
    ratio = observed / max(expected, 1.0)
    if is_vacant and observed > 50:
        return LeakageIncident.RiskLevel.CRITICAL if observed > 250 else LeakageIncident.RiskLevel.HIGH
    if ratio >= 3.0 or anomaly_score <= -0.18:
        return LeakageIncident.RiskLevel.CRITICAL
    if ratio >= 2.2 or anomaly_score <= -0.10:
        return LeakageIncident.RiskLevel.HIGH
    if ratio >= 1.6 or anomaly_score <= -0.04:
        return LeakageIncident.RiskLevel.MEDIUM
    return LeakageIncident.RiskLevel.LOW


def run_isolation_forest_scan(organization=None, contamination: float = 0.08) -> dict:
    records_qs = ConsumptionRecord.objects.select_related(
        "household", "household__locality", "household__locality__zone", "household__organization"
    ).order_by("-period_date")

    if organization:
        records_qs = records_qs.filter(household__organization=organization)

    records = list(records_qs[:1500])
    if len(records) < 8:
        return {"evaluated": 0, "anomalies_detected": 0, "incidents_created": 0}

    # Build feature matrix: [total_liters, expected_liters, ratio, peak_ratio, is_vacant]
    features = []
    for r in records:
        expected = max(r.baseline_expected_liters or (r.household.occupants_count * 145.0), 50.0)
        ratio = r.total_liters / expected
        peak_ratio = r.peak_hour_liters / max(r.total_liters, 1.0)
        features.append([
            float(r.total_liters),
            float(expected),
            float(ratio),
            float(peak_ratio),
            1.0 if r.household.is_vacant else 0.0,
        ])

    X = np.array(features, dtype=float)
    model = IsolationForest(
        n_estimators=120,
        contamination=min(max(contamination, 0.02), 0.25),
        random_state=42,
    )
    preds = model.fit_predict(X)
    scores = model.decision_function(X)

    # Deduplicate by keeping latest record per household
    seen_households = set()
    anomalies_count = 0
    incidents_created = 0

    for idx, rec in enumerate(records):
        if rec.household_id in seen_households:
            continue
        seen_households.add(rec.household_id)

        meter = WaterMeter.objects.filter(household=rec.household).first()
        if not meter:
            continue

        expected = max(rec.baseline_expected_liters or (rec.household.occupants_count * 145.0), 50.0)
        ratio = rec.total_liters / expected
        score = float(scores[idx])
        is_anom = bool(preds[idx] == -1 or ratio >= 2.1 or (rec.household.is_vacant and rec.total_liters > 60))

        incident = None
        if is_anom:
            anomalies_count += 1
            existing_open = LeakageIncident.objects.filter(
                meter=meter,
                investigation_status__in=[
                    LeakageIncident.InvestigationStatus.OPEN,
                    LeakageIncident.InvestigationStatus.ASSIGNED,
                    LeakageIncident.InvestigationStatus.INVESTIGATING,
                ],
            ).exists()
            if not existing_open:
                risk = _classify_risk(rec.total_liters, expected, score, rec.household.is_vacant)
                category = (
                    "vacant_property_flow"
                    if rec.household.is_vacant
                    else ("sudden_consumption_spike" if ratio >= 2.2 else "continuous_unusual_flow")
                )
                engineer = User.objects.filter(
                    organization=rec.household.organization,
                    role_code=RoleCode.FIELD_ENGINEER,
                    is_active=True,
                ).first()

                inc_code = f"LEAK-{timezone.now().strftime('%m%d')}-{uuid.uuid4().hex[:5].upper()}"
                incident = LeakageIncident.objects.create(
                    organization=rec.household.organization,
                    zone=rec.zone,
                    locality=rec.locality,
                    meter=meter,
                    pipeline=meter.pipeline,
                    assigned_engineer=engineer,
                    incident_code=inc_code,
                    anomaly_category=category,
                    detected_at=timezone.now(),
                    observed_consumption_liters=round(rec.total_liters, 2),
                    expected_consumption_liters=round(expected, 2),
                    anomaly_score=round(score, 4),
                    risk_classification=risk,
                    investigation_status=(
                        LeakageIncident.InvestigationStatus.ASSIGNED
                        if engineer
                        else LeakageIncident.InvestigationStatus.OPEN
                    ),
                    latitude=rec.household.latitude,
                    longitude=rec.household.longitude,
                )
                incidents_created += 1

                alert_sev = Alert.Severity.CRITICAL if risk == LeakageIncident.RiskLevel.CRITICAL else (
                    Alert.Severity.HIGH if risk == LeakageIncident.RiskLevel.HIGH else Alert.Severity.MEDIUM
                )
                alert = Alert.objects.create(
                    organization=rec.household.organization,
                    zone=rec.zone,
                    locality=rec.locality,
                    assigned_authority=engineer,
                    alert_code=f"ALT-{uuid.uuid4().hex[:7].upper()}",
                    severity=alert_sev,
                    category=Alert.Category.POTENTIAL_LEAKAGE,
                    location_label=f"{rec.locality.name} ({meter.meter_serial})",
                    description=(
                        f"Suspected leakage detected on meter {meter.meter_serial}: "
                        f"observed {round(rec.total_liters, 1)}L vs expected {round(expected, 1)}L."
                    ),
                    escalation_history=[{"event": "Auto-generated by IsolationForest", "timestamp": timezone.now().isoformat()}],
                )
                if engineer:
                    Notification.objects.create(
                        recipient=engineer,
                        alert=alert,
                        title=f"[{risk.upper()}] Suspected Leakage {inc_code}",
                        message=alert.description,
                    )

        AnomalyDetectionResult.objects.create(
            incident=incident,
            meter=meter,
            model_name="IsolationForest",
            model_version="v1.0.0",
            raw_score=round(score, 4),
            is_anomaly=is_anom,
            feature_snapshot={
                "observed_liters": round(rec.total_liters, 2),
                "expected_liters": round(expected, 2),
                "ratio": round(ratio, 2),
                "is_vacant": rec.household.is_vacant,
            },
        )

    # Also evaluate upstream vs downstream pipeline loss
    pipes_qs = Pipeline.objects.select_related("organization", "zone", "locality")
    if organization:
        pipes_qs = pipes_qs.filter(organization=organization)
    for pipe in pipes_qs:
        if pipe.upstream_flow_lpm > 0:
            loss_ratio = (pipe.upstream_flow_lpm - pipe.downstream_flow_lpm) / pipe.upstream_flow_lpm
            if loss_ratio > 0.18 and pipe.status == Pipeline.Status.ACTIVE:
                pipe.status = Pipeline.Status.SUSPECTED_LEAK
                pipe.save(update_fields=["status"])

    return {
        "evaluated": len(seen_households),
        "anomalies_detected": anomalies_count,
        "incidents_created": incidents_created,
    }
