from config.readiness import check_database_connection
from apps.operations.email_templates import format_alert_email

def test_readiness_and_email(db):
    assert check_database_connection() is True
    subj, body = format_alert_email("ALT-1", "critical", "Zone A", "Burst detected")
    assert "CRITICAL" in subj and "Zone A" in body
