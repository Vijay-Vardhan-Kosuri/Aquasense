from django.utils import timezone
def is_complaint_overdue(created_at, max_hours: int = 48) -> bool:
    return (timezone.now() - created_at).total_seconds() > max_hours * 3600
