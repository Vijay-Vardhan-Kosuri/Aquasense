from apps.accounts.rbac_summary import get_role_capabilities, is_read_only_role

def test_rbac_matrix():
    assert "users.manage" in get_role_capabilities("super_admin")
    assert "complaints.submit" in get_role_capabilities("resident")
    assert is_read_only_role("auditor") is True
    assert is_read_only_role("zone_manager") is False
