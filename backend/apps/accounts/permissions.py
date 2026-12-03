from rest_framework.permissions import BasePermission, SAFE_METHODS

from apps.accounts.models import RoleCode


ROLE_DEFINITIONS = [
    (RoleCode.SUPER_ADMIN, "Super Admin", 1, "Full platform administration across all organizations and regions."),
    (RoleCode.WATER_AUTHORITY_ADMIN, "Water Authority Administrator", 2, "Manages assigned water authority organization, zones, facilities, and staff."),
    (RoleCode.ZONE_MANAGER, "Zone Manager", 3, "Manages assigned geographical distribution zone, localities, schedules, and work assignments."),
    (RoleCode.FIELD_ENGINEER, "Field Engineer", 4, "Investigates leakage incidents, inspects infrastructure, and verifies repairs."),
    (RoleCode.FIELD_TECHNICIAN, "Field Technician", 5, "Executes assigned work orders, records field meter readings, and updates maintenance tasks."),
    (RoleCode.DATA_ANALYST, "Data Analyst", 6, "Monitors ETL pipelines, data quality, consumption analytics, anomaly detection, and forecasting."),
    (RoleCode.RESIDENT, "Resident / Household User", 7, "Views personal household consumption, bills, schedules, and submits complaints."),
    (RoleCode.AUDITOR, "Auditor / Read-Only Inspector", 8, "Read-only access to operational records, audit logs, pipeline reports, and exports."),
]


PERMISSIONS_CATALOG = [
    ("users.manage", "accounts", "Manage Users & Roles"),
    ("organizations.manage", "geography", "Manage Organizations"),
    ("geography.manage", "geography", "Manage Districts, Cities, Zones & Localities"),
    ("geography.view", "geography", "View Geographical Hierarchy"),
    ("infrastructure.manage", "infrastructure", "Manage Reservoirs, Tanks, Pumps & Pipelines"),
    ("infrastructure.view", "infrastructure", "View Water Infrastructure"),
    ("readings.ingest", "readings", "Ingest Manual, CSV, Excel & API Readings"),
    ("readings.view", "readings", "View Meter Readings & Consumption"),
    ("pipelines.run", "intelligence", "Trigger ETL Pipelines & ML Models"),
    ("pipelines.view", "intelligence", "View Pipeline Execution & Data Quality"),
    ("analytics.view", "intelligence", "View Consumption Analytics & Forecasts"),
    ("incidents.investigate", "intelligence", "Investigate & Resolve Leakage Incidents"),
    ("incidents.view", "intelligence", "View Leakage Incidents & Anomalies"),
    ("alerts.manage", "operations", "Acknowledge, Escalate & Resolve Alerts"),
    ("alerts.view", "operations", "View Operational Alerts"),
    ("complaints.submit", "operations", "Submit Water Supply & Leakage Complaints"),
    ("complaints.manage", "operations", "Assign & Resolve Complaints"),
    ("workorders.manage", "infrastructure", "Create & Assign Work Orders"),
    ("workorders.execute", "infrastructure", "Execute Assigned Work Orders & Inspections"),
    ("reports.export", "operations", "Export CSV & Excel Reports"),
    ("audit.view", "operations", "View Audit Logs"),
    ("system.configure", "accounts", "Manage ML Config & System Settings"),
]


ROLE_PERMISSION_MAP = {
    RoleCode.SUPER_ADMIN: [p[0] for p in PERMISSIONS_CATALOG],
    RoleCode.WATER_AUTHORITY_ADMIN: [
        "users.manage",
        "geography.manage",
        "geography.view",
        "infrastructure.manage",
        "infrastructure.view",
        "readings.ingest",
        "readings.view",
        "pipelines.view",
        "analytics.view",
        "incidents.investigate",
        "incidents.view",
        "alerts.manage",
        "alerts.view",
        "complaints.manage",
        "workorders.manage",
        "reports.export",
        "audit.view",
    ],
    RoleCode.ZONE_MANAGER: [
        "geography.view",
        "infrastructure.manage",
        "infrastructure.view",
        "readings.ingest",
        "readings.view",
        "analytics.view",
        "incidents.investigate",
        "incidents.view",
        "alerts.manage",
        "alerts.view",
        "complaints.manage",
        "workorders.manage",
        "reports.export",
    ],
    RoleCode.FIELD_ENGINEER: [
        "geography.view",
        "infrastructure.view",
        "readings.view",
        "incidents.investigate",
        "incidents.view",
        "alerts.manage",
        "alerts.view",
        "workorders.execute",
    ],
    RoleCode.FIELD_TECHNICIAN: [
        "geography.view",
        "infrastructure.view",
        "readings.ingest",
        "readings.view",
        "alerts.view",
        "workorders.execute",
    ],
    RoleCode.DATA_ANALYST: [
        "geography.view",
        "infrastructure.view",
        "readings.ingest",
        "readings.view",
        "pipelines.run",
        "pipelines.view",
        "analytics.view",
        "incidents.view",
        "alerts.view",
        "reports.export",
    ],
    RoleCode.RESIDENT: [
        "geography.view",
        "readings.view",
        "alerts.view",
        "complaints.submit",
    ],
    RoleCode.AUDITOR: [
        "geography.view",
        "infrastructure.view",
        "readings.view",
        "pipelines.view",
        "analytics.view",
        "incidents.view",
        "alerts.view",
        "reports.export",
        "audit.view",
    ],
}


def user_has_role(user, allowed_roles):
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.role_code == RoleCode.SUPER_ADMIN or user.is_superuser:
        return True
    return user.role_code in allowed_roles


def user_has_permission(user, perm_code: str) -> bool:
    if not user or not user.is_authenticated or not user.is_active:
        return False
    if user.role_code == RoleCode.SUPER_ADMIN or user.is_superuser:
        return True
    return perm_code in ROLE_PERMISSION_MAP.get(user.role_code, [])


class IsActiveAuthenticated(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_active)


class RoleRequiredPermission(BasePermission):
    """
    Checks `allowed_roles` or `permission_map` on the DRF view.
    Auditors are strictly denied non-SAFE HTTP methods everywhere.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False

        if user.role_code == RoleCode.AUDITOR and request.method not in SAFE_METHODS:
            return False

        if user.role_code == RoleCode.SUPER_ADMIN or user.is_superuser:
            return True

        perm_map = getattr(view, "permission_map", None)
        if perm_map:
            action = getattr(view, "action", None)
            needed = perm_map.get(action) or perm_map.get(request.method)
            if needed:
                return user_has_permission(user, needed)

        allowed_roles = getattr(view, "allowed_roles", None)
        if allowed_roles is not None:
            return user.role_code in allowed_roles

        required_perm = getattr(view, "required_permission", None)
        if required_perm:
            return user_has_permission(user, required_perm)

        return True


def scope_queryset_for_user(
    queryset,
    user,
    org_field="organization",
    zone_field=None,
    resident_field=None,
):
    """Enforce multi-organization, zone, and household-level isolation."""
    if not user or not user.is_authenticated:
        return queryset.none()

    if user.role_code == RoleCode.SUPER_ADMIN or user.is_superuser:
        return queryset

    if user.role_code == RoleCode.RESIDENT:
        if resident_field:
            return queryset.filter(**{resident_field: user})
        if zone_field and user.assigned_zone_id:
            return queryset.filter(**{f"{zone_field}_id": user.assigned_zone_id})
        if org_field and user.organization_id:
            return queryset.filter(**{f"{org_field}_id": user.organization_id})
        return queryset.none()

    if user.organization_id and org_field:
        queryset = queryset.filter(**{f"{org_field}_id": user.organization_id})

    if user.role_code in (RoleCode.ZONE_MANAGER, RoleCode.FIELD_ENGINEER, RoleCode.FIELD_TECHNICIAN):
        if zone_field and user.assigned_zone_id:
            queryset = queryset.filter(**{f"{zone_field}_id": user.assigned_zone_id})

    return queryset
