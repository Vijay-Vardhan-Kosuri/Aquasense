import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.accounts.models import RoleCode, User


@pytest.fixture
def seeded_env(db):
    call_command("bootstrap_aquasense", "--with-demo-data")
    return True


@pytest.mark.django_db
def test_health_and_public_impact(seeded_env):
    client = APIClient()
    res = client.get("/api/v1/health/")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    impact = client.get("/api/v1/public/impact/")
    assert impact.status_code == 200
    data = impact.json()
    assert data["total_households_monitored"] >= 20
    assert data["active_distribution_zones"] >= 3


@pytest.mark.django_db
def test_jwt_login_and_rbac_enforcement(seeded_env):
    client = APIClient()
    login_res = client.post(
        "/api/v1/auth/login/",
        {"email": "auditor@aquasense.org", "password": "AquaDemo@2026!"},
        format="json",
    )
    assert login_res.status_code == 200
    token = login_res.data["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    # Auditor can read audit logs
    audit_res = client.get("/api/v1/audit-logs/")
    assert audit_res.status_code == 200

    # Auditor cannot mutate alerts or run pipelines
    mut_res = client.post("/api/v1/pipelines/run-etl/", {}, format="json")
    assert mut_res.status_code == 403


@pytest.mark.django_db
def test_resident_isolation_and_complaint_creation(seeded_env):
    client = APIClient()
    login_res = client.post(
        "/api/v1/auth/login/",
        {"email": "resident@aquasense.org", "password": "AquaDemo@2026!"},
        format="json",
    )
    assert login_res.status_code == 200
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")

    # Resident can see own dashboard summary
    dash = client.get("/api/v1/dashboard/summary/")
    assert dash.status_code == 200
    assert dash.data["role"] == RoleCode.RESIDENT

    # Resident cannot list all platform users
    users_res = client.get("/api/v1/users/")
    assert users_res.status_code == 403

    # Resident can submit a complaint
    comp = client.post(
        "/api/v1/complaints/",
        {"category": "water_leakage", "subject": "Pipe drip near gate", "description": "Steady leak since morning"},
        format="json",
    )
    assert comp.status_code == 201
    assert comp.data["ticket_number"].startswith("CMP-")
