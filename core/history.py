import json
import threading
from datetime import datetime
from pathlib import Path

DATA_DIR = Path.home() / ".local" / "share" / "wifi-scanner"
HISTORY_FILE = DATA_DIR / "history.json"
_history_lock = threading.Lock()


def record_scan(networks):
    timestamp = datetime.now().isoformat(timespec="seconds")
    snapshot = {
        "timestamp": timestamp,
        "networks": [
            {"ssid": n["ssid"], "signal": n["signal"], "security": n["security"],
             "band": _band(n["best"]["frequency"])}
            for n in networks
        ],
    }

    def _write_async():
        with _history_lock:
            try:
                DATA_DIR.mkdir(parents=True, exist_ok=True)
                try:
                    history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
                except (FileNotFoundError, json.JSONDecodeError):
                    history = []
                history.append(snapshot)
                HISTORY_FILE.write_text(json.dumps(history[-500:], indent=2), encoding="utf-8")
            except Exception:
                pass

    threading.Thread(target=_write_async, daemon=True).start()
    return snapshot


def load_history(limit=100):
    with _history_lock:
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