def estimate_water_bill(liters: float, tariff_per_kl: float = 18.5) -> float:
    kl = max(float(liters), 0.0) / 1000.0
    return round(kl * float(tariff_per_kl), 2)

def apply_conservation_rebate(bill_amount: float, wastage_liters: float) -> float:
    return round(bill_amount * 0.95, 2) if wastage_liters <= 0 else round(bill_amount, 2)
