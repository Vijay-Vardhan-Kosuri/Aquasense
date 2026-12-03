from django.db.models import Count
from apps.operations.models import AuditLog

def summarize_audit_events():
    return {"total_events": AuditLog.objects.count(), "by_action": list(AuditLog.objects.values("action").annotate(count=Count("id")))}
