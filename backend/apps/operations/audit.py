from apps.operations.models import AuditLog


def get_client_ip(request):
    if not request:
        return ""
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def record_audit_log(
    actor,
    action: str,
    resource_type: str,
    resource_id: str = "",
    details: dict | None = None,
    organization=None,
    request=None,
):
    org = organization or (getattr(actor, "organization", None) if actor and actor.is_authenticated else None)
    return AuditLog.objects.create(
        actor=actor if actor and getattr(actor, "is_authenticated", False) else None,
        actor_email=getattr(actor, "email", "") if actor else "",
        actor_role=getattr(actor, "role_code", "") if actor else "",
        organization=org,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id),
        details=details or {},
        ip_address=get_client_ip(request),
    )
