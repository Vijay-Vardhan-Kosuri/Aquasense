from types import SimpleNamespace
import pytest
from rest_framework.exceptions import PermissionDenied
from apps.accounts.tenant_guard import assert_same_org

def test_tenant_guard():
    admin = SimpleNamespace(role_code="super_admin", organization_id=1)
    assert_same_org(admin, 2)
    mgr = SimpleNamespace(role_code="zone_manager", organization_id=1)
    with pytest.raises(PermissionDenied):
        assert_same_org(mgr, 2)
