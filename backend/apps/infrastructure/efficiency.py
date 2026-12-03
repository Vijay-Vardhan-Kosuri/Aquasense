def compute_distribution_efficiency(supplied_liters: float, billed_liters: float) -> dict:
    if supplied_liters <= 0:
        return {"efficiency_pct": 0.0, "loss_liters": 0.0}
    loss = max(round(supplied_liters - billed_liters, 2), 0.0)
    eff = round((billed_liters / supplied_liters) * 100.0, 2)
    return {"efficiency_pct": eff, "loss_liters": loss}

def compute_nrw_pct(supplied_liters: float, billed_liters: float) -> float:
    res = compute_distribution_efficiency(supplied_liters, billed_liters)
    return round(max(100.0 - res["efficiency_pct"], 0.0), 2)
