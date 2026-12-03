import random
def simulate_household_reading(occupants: int = 4, inject_leak: bool = False) -> float:
    base = occupants * 145.0 * random.uniform(0.85, 1.15)
    return round(base * 3.2 if inject_leak else base, 2)
