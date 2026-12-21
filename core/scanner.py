import os
import re
import shutil
import subprocess
from collections import defaultdict
import time

FIELDS = "IN-USE,BSSID,SSID,MODE,CHAN,FREQ,RATE,SIGNAL,SECURITY,WPA-FLAGS,RSN-FLAGS,DEVICE"

_LAST_SCAN_TIME = 0

def _run_nmcli(*args, timeout=15):
    if not shutil.which("nmcli"):
        raise RuntimeError("nmcli was not found. Install NetworkManager.")
    env = {**os.environ, "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"}
    result = subprocess.run(
        ["nmcli", *args], capture_output=True, text=True,
        timeout=timeout, env=env
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "NetworkManager command failed")
    return result.stdout


def _split_terse(line):
    """Optimized nmcli terse output splitter."""
    parts, current, escaped = [], [], False
    for char in line:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == ":":
            parts.append("".join(current))
            current = []
        else:
            current.append(char)
    if escaped:
        current.append("\\")
    parts.append("".join(current))
    return parts


def _number(value):
    match = re.match(r"\s*(\d+)", value or "")
    return int(match.group(1)) if match else 0


def scan_networks(rescan=False):
    """Return visible Wi-Fi networks with optimized caching and parsing."""
    global _LAST_SCAN_TIME
    now = time.time()
    
    if rescan:
        if now - _LAST_SCAN_TIME < 4:
            rescan = False
        else:
            try:
                _run_nmcli("dev", "wifi", "rescan", timeout=10)
                _LAST_SCAN_TIME = time.time()
            except RuntimeError:
                pass

    output = _run_nmcli("-t", "-f", FIELDS, "dev", "wifi", "list", "--rescan", "no")
    grouped = defaultdict(list)

    for line in output.splitlines():
        if not line:
            continue
        fields = _split_terse(line)
        if len(fields) < 12:
            continue
        in_use, bssid, ssid, mode, channel, freq, rate, signal, security, wpa, rsn, device = fields[:12]
        if not ssid:
            continue
        grouped[ssid].append({
            "bssid": bssid,
            "mode": mode,
            "channel": channel,
            "frequency": _number(freq),
            "rate": rate,
            "signal": _number(signal),
            "active": in_use.strip() == "*",
            "device": device,
            "security": security,
            "flags": rsn or wpa,
        })

    networks = []
    for ssid, access_points in grouped.items():
        access_points.sort(key=lambda ap: (not ap["active"], -ap["signal"]))
        best = access_points[0]
        networks.append({
            "ssid": ssid,
            "signal": best["signal"],
            "security": best["security"] or "Unknown",
            "secure": best["security"] not in ("", "--"),
            "active": any(ap["active"] for ap in access_points),
            "best": best,
            "access_points": access_points,
        })

    networks.sort(key=lambda item: (not item["active"], -item["signal"], item["ssid"].lower()))
    return networks


def get_connection_info(device):
    """Read general connection metadata for the selected wireless interface."""
    try:
        output = _run_nmcli(
            "-t", "-e", "no", "-f",
            "GENERAL.HWADDR,GENERAL.CONNECTION,IP4.ADDRESS,IP4.GATEWAY,IP4.DNS",
            "dev", "show", device
        )
    except RuntimeError:
        return {}

    info = {"ip": [], "dns": [], "gateway": "", "mac": "", "profile": ""}
    for line in output.splitlines():
        key, _, value = line.partition(":")
        value = value.strip()
        if not value:
            continue
        if key.startswith("IP4.ADDRESS"):
            info["ip"].append(value)
        elif key.startswith("IP4.DNS"):
            info["dns"].append(value)
        elif key == "IP4.GATEWAY":
            info["gateway"] = value
        elif key == "GENERAL.HWADDR":
            info["mac"] = value
        elif key == "GENERAL.CONNECTION":
            info["profile"] = value
    return info


def frequency_band(frequency):
    if not frequency:
        return "Unknown"
    if frequency < 3000:
        return "2.4 GHz"
    if frequency < 5925:
        return "5 GHz"
    return "6 GHz"


def signal_quality(signal):
    if signal >= 80:
        return "Excellent"
    if signal >= 60:
        return "Good"
    if signal >= 40:
        return "Fair"
    if signal >= 20:
        return "Weak"
    return "Very weak"


def encryption_summary(flags):
    tokens = set((flags or "").split())
    auth = []
    for key, label in (("psk", "PSK"), ("sae", "WPA3-SAE"),
                       ("802.1x", "802.1X"), ("owe", "OWE")):
        if key in tokens:
            auth.append(label)
    ciphers = []
    for key, label in (("pair_ccmp", "AES/CCMP"), ("pair_tkip", "TKIP"),
                       ("pair_gcmp", "GCMP"), ("pair_gcmp256", "GCMP-256")):
        if key in tokens:
            ciphers.append(label)
    return " · ".join(x for x in (", ".join(auth), ", ".join(ciphers)) if x) or "Not reported"