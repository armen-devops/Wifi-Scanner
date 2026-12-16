import csv
import json


def export_json(path, networks):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(_serializable(networks), file, indent=2, ensure_ascii=False)


def export_csv(path, networks):
    columns = ["ssid", "signal", "quality", "security", "connected",
               "band", "channel", "frequency_mhz", "access_point_count"]
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for net in networks:
            ap = net["best"]
            writer.writerow({
                "ssid": net["ssid"],
                "signal": net["signal"],
                "quality": _quality(net["signal"]),
                "security": net["security"],
                "connected": net["active"],
                "band": _band(ap["frequency"]),
                "channel": ap["channel"],
                "frequency_mhz": ap["frequency"],
                "access_point_count": len(net["access_points"]),
            })


def _serializable(networks):
    result = []
    for net in networks:
        result.append({
            "ssid": net["ssid"], "signal": net["signal"],
            "security": net["security"], "connected": net["active"],
            "best_access_point": net["best"],
            "access_points": net["access_points"],
        })
    return result


def _band(freq):
    if not freq:
        return "Unknown"
    if freq < 3000:
        return "2.4 GHz"
    if freq < 5925:
        return "5 GHz"
    return "6 GHz"


def _quality(signal):
    if signal >= 80: return "Excellent"
    if signal >= 60: return "Good"
    if signal >= 40: return "Fair"
    if signal >= 20: return "Weak"
    return "Very weak"
