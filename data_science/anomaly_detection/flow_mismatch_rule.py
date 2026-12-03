def is_flow_mismatch(upstream_lpm: float, downstream_lpm: float, max_loss_ratio: float = 0.18) -> bool:
    if upstream_lpm <= 0:
        return False
    return ((upstream_lpm - downstream_lpm) / upstream_lpm) > max_loss_ratio
