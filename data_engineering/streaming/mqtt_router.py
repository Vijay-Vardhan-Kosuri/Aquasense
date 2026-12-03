def parse_mqtt_topic(topic: str) -> dict:
    parts = topic.strip("/").split("/")
    if len(parts) >= 4 and parts[0] == "aquasense":
        return {"org_code": parts[1], "meter_serial": parts[3]}
    return {}
