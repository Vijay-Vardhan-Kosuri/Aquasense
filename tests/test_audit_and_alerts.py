from django.core.management import call_command
from apps.operations.audit_summary import summarize_audit_events
from apps.operations.alert_digest import get_open_alert_summary

def test_audit_and_alerts_summary(db):
    call_command("bootstrap_aquasense", "--with-demo-data")
    assert summarize_audit_events()["total_events"] >= 1
    assert "total_open" in get_open_alert_summary()
