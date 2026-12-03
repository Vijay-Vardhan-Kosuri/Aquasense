from apps.operations.models import Alert
def get_open_alert_summary():
    qs = Alert.objects.filter(is_resolved=False)
    return {"total_open": qs.count(), "critical": qs.filter(severity="critical").count()}
