from apps.infrastructure.workorder_utils import generate_workorder_code
from apps.infrastructure.flow_balance import compute_segment_loss_pct

def test_workorder_and_flow():
    assert generate_workorder_code("CEN").startswith("WO-CEN-")
    assert compute_segment_loss_pct(1000.0, 750.0) == 25.0
