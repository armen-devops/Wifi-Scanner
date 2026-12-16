import re


def wifi_qr_payload(ssid, password, security):
    """Create a standard Wi-Fi QR payload from user-entered network details."""
    def escape(value):
        return re.sub(r'([\\;,:"])', r"\\\1", value)

    security_upper = (security or "").upper()
    if security_upper in ("", "--", "OPEN"):
        kind = "nopass"
    elif "WEP" in security_upper:
        kind = "WEP"
    elif "WPA3" in security_upper and "WPA2" not in security_upper:
        kind = "SAE"
    else:
        kind = "WPA"

    payload = f"WIFI:T:{kind};S:{escape(ssid)};"
    if kind != "nopass":
        payload += f"P:{escape(password)};"
    return payload + ";"


def save_qr(path, ssid, password, security):
    try:
        import qrcode
    except ImportError as exc:
        raise RuntimeError("Install the QR dependency with: pip install 'qrcode[pil]'") from exc
    image = qrcode.make(wifi_qr_payload(ssid, password, security))
    image.save(path)
