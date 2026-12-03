def format_alert_email(alert_code: str, severity: str, location: str, description: str) -> tuple[str, str]:
    return f"[AquaSense {severity.upper()}] {alert_code}", f"Location: {location}\nDetails: {description}"
