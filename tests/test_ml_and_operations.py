import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.intelligence.models import ForecastResult, LeakageIncident
from data_science.anomaly_detection.isolation_forest_detector import run_isolation_forest_scan
from data_science.forecasting.demand_forecaster import generate_demand_forecasts


@pytest.mark.django_db
def test_ml_anomaly_detection_forecasting_and_exports(db):
    call_command("bootstrap_aquasense", "--with-demo-data")
    scan = run_isolation_forest_scan()
    assert scan["evaluated"] >= 10
    assert LeakageIncident.objects.exists()

    fc = generate_demand_forecasts()
    assert fc["forecasts_generated"] >= 8
    assert ForecastResult.objects.exists()

    client = APIClient()
    login_res = client.post(
        "/api/v1/auth/login/",
        {"email": "analyst@aquasense.org", "password": "AquaDemo@2026!"},
        format="json",
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")

    csv_resp = client.get("/api/v1/reports/export/?type=leakage_incidents&format=csv")
    assert csv_resp.status_code == 200
    assert b"incident_code" in csv_resp.content

    xlsx_resp = client.get("/api/v1/reports/export/?type=demand_forecasting&format=xlsx")
    assert xlsx_resp.status_code == 200
    assert len(xlsx_resp.content) > 500
