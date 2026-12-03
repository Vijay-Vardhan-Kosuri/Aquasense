from django.utils import timezone
def is_meter_stale(last_reading_at, max_hours: int = 72) -> bool:
    if not last_reading_at:
        return True
    return (timezone.now() - last_reading_at).total_seconds() > max_hours * 3600
