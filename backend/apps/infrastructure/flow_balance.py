def compute_segment_loss_pct(upstream_lpm: float, downstream_lpm: float) -> float:
    if upstream_lpm <= 0:
        return 0.0
    return round(max(((upstream_lpm - downstream_lpm) / upstream_lpm) * 100.0, 0.0), 2)
