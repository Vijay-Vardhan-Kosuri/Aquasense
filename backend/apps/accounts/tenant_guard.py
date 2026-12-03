from rest_framework.exceptions import PermissionDenied
def assert_same_org(actor, target_org_id):
    if actor.role_code != "super_admin" and actor.organization_id != target_org_id:
        raise PermissionDenied("Cross-organization access is prohibited.")
