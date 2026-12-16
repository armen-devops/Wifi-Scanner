import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path.home() / ".local" / "share" / "wifi-scanner"
HISTORY_FILE = DATA_DIR / "history.json"


def record_scan(networks):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().isoformat(timespec="seconds")
    try:
        history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        history = []

    snapshot = {
        "timestamp": timestamp,
        "networks": [
            {"ssid": n["ssid"], "signal": n["signal"], "security": n["security"],
             "band": _band(n["best"]["frequency"])}
            for n in networks
        ],
    }
    history.append(snapshot)
    # Keep the file bounded while retaining useful recent history.
    HISTORY_FILE.write_text(json.dumps(history[-500:], indent=2), encoding="utf-8")
    return snapshot


def load_history(limit=100):
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return data[-limit:]
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _band(freq):
    if not freq:
        return "Unknown"
    if freq < 3000:
        return "2.4 GHz"
    if freq < 5925:
        return "5 GHz"
    return "6 GHz"
