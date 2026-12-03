FACTORS = {"l": 1.0, "liter": 1.0, "liters": 1.0, "kl": 1000.0, "m3": 1000.0, "gal": 3.78541}

def to_liters(value: float, unit: str = "L") -> float:
    factor = FACTORS.get(str(unit or "l").strip().lower(), 1.0)
    return round(float(value) * factor, 3)

SUPPORTED_UNITS = tuple(FACTORS.keys())
