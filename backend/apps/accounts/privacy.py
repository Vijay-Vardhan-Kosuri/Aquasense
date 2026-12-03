def mask_email(email: str) -> str:
    if "@" not in (email or ""):
        return "***"
    local, dom = email.split("@", 1)
    return f"{local[:2]}***@{dom}"

def mask_phone(phone: str) -> str:
    digits = str(phone or "").strip()
    return f"***-{digits[-4:]}" if len(digits) >= 4 else "****"

__all__ = ["mask_email", "mask_phone"]
