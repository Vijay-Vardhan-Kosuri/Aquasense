import hashlib

def reading_fingerprint(meter_serial: str, ts_iso: str, liters: float) -> str:
    raw = f"{meter_serial.strip()}|{ts_iso}|{round(float(liters), 3)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def filter_unique_keys(keys: list[str]) -> list[str]:
    return list(dict.fromkeys(keys))
