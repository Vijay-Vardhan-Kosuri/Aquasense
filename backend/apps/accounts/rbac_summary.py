from apps.accounts.permissions import ROLE_PERMISSION_MAP

def get_role_capabilities(role_code: str) -> list[str]:
    return list(ROLE_PERMISSION_MAP.get(role_code, []))

def is_read_only_role(role_code: str) -> bool:
    return role_code == "auditor"
