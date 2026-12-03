def is_valid_coordinate(lat: float, lng: float) -> bool:
    return -90.0 <= float(lat) <= 90.0 and -180.0 <= float(lng) <= 180.0
