from django.db.models import Count
from apps.operations.models import AuditLog

def summarize_audit_events():
    return {"total_events": AuditLog.objects.count(), "by_action": list(AuditLog.objects.values("action").annotate(count=Count("id")))}

def get_recent_security_actions(limit: int = 20):
    return AuditLog.objects.filter(action__in=["USER_LOGIN", "USER_CREATED", "USER_STATUS_TOGGLED"])[:limit]
