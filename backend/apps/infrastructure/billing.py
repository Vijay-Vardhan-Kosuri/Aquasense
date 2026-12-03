def estimate_water_bill(liters: float, tariff_per_kl: float = 18.5) -> float:
    kl = max(float(liters), 0.0) / 1000.0
    return round(kl * float(tariff_per_kl), 2)
