import uuid
from django.utils import timezone
def generate_workorder_code(zone_code: str = "GEN") -> str:
    return f"WO-{zone_code}-{timezone.now().strftime('%y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
