# AquaSense RBAC & Security Specification

## 8 Hierarchical Roles
1. `super_admin`: Full platform access across all organizations, regions, users, ML configuration, and audit logs.
2. `water_authority_admin`: Organization-scoped authority over districts, zones, facilities, staff, alerts, complaints, and reports.
3. `zone_manager`: Zone-scoped control over localities, meters, supply schedules, leakage investigations, and work order assignment.
4. `field_engineer`: Investigates assigned leakage incidents, inspects pipelines, confirms physical leaks, and closes verified incidents.
5. `field_technician`: Executes assigned work orders, logs field meter readings, reports faulty meters, and submits maintenance logs.
6. `data_analyst`: Runs medallion ETL and ML pipelines, inspects data quality metrics, views analytics/forecasts, and exports reports.
7. `resident`: Scoped strictly to own household, water meter, estimated bill, supply schedule, notifications, and complaint submissions.
8. `auditor`: Read-only access across operational records, audit trails, pipeline logs, and report exports (`SAFE_METHODS` enforced).

## Enforcement Controls
- Backend enforcement via `RoleRequiredPermission` and `scope_queryset_for_user(...)` on every API view.
- JWT access + refresh token rotation with token blacklisting on logout.
- Initial Super Admin provisioned exclusively from environment variables via `python manage.py bootstrap_aquasense`.
