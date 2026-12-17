# NetScope — Wi-Fi Scanner for Linux

A CustomTkinter desktop application that displays nearby Wi-Fi networks using NetworkManager's `nmcli`.

## 📸 Screenshots

### Main Dashboard
![NETSCOPE Wi-Fi Scanner](screenshot/NETSCOPE-Wi‑Fi-Scanner-Dashboard.png)

## Features

- Periodically scans nearby visible Wi-Fi networks.
- Shows SSID, signal percentage, signal quality, security, band, channel and access-point count.
- Shows detailed BSSID/access-point information and current connection metadata.
- Search by network name or BSSID; filter by 2.4/5/6 GHz and secured/open networks.
- Sort by signal or name.
- Signal history in memory during the current session.
- Persistent scan snapshots in `~/.local/share/wifi-scanner/history.json`.
- Export current results to CSV or JSON.
- Light, dark and system appearance modes.
- Create a Wi-Fi QR image using a password entered by the user.

## Privacy and scope

This is a passive nearby-network discovery tool. It does not attempt to connect to networks, capture traffic, deauthenticate clients, crack passwords, or audit access points. For safety, it does not read passwords stored by NetworkManager. QR codes for secured networks are generated only from a password the user explicitly types.

Only scan networks in environments where you are allowed to do so. Network names, BSSIDs and signal measurements can reveal information about nearby devices and locations; handle exported files accordingly.

## Requirements

- Ubuntu Linux (or another Linux desktop using NetworkManager)
- Python 3.10+
- NetworkManager and `nmcli`
- A working Wi-Fi adapter
- Tk support for Python (Ubuntu package `python3-tk`)

## Installation

```bash
sudo apt update
sudo apt install -y network-manager python3-tk python3-venv
```

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the NetworkManager service is not running:

```bash
sudo systemctl enable --now NetworkManager
```

Check that `nmcli` can see the wireless adapter:

```bash
nmcli radio wifi
nmcli device status
nmcli device wifi list
```

Run:

```bash
python main.py
```

## Project structure

```text
wifi-scanner/
├── main.py
├── requirements.txt
├── README.md
├── core/
│   ├── __init__.py
│   ├── scanner.py
│   └── history.py
├── ui/
│   ├── __init__.py
│   ├── main_window.py
│   └── details_window.py
└── utils/
    ├── __init__.py
    ├── exporter.py
    └── qr_generator.py
```

## How it works

1. `core/scanner.py` calls `nmcli` to read the scan results supplied by NetworkManager.
2. Scanning runs in a worker thread so the UI does not freeze.
3. The main thread receives results through a thread-safe queue and updates CustomTkinter widgets.
4. `core/history.py` stores timestamped snapshots locally.
5. `utils/exporter.py` writes the current scan to CSV or JSON.
6. `utils/qr_generator.py` builds a standard Wi-Fi QR payload and saves a PNG.
7. `ui/details_window.py` displays per-network details and QR creation.
8. `ui/main_window.py` builds the dashboard, filters, statistics and refresh controls.

## Troubleshooting

### `nmcli was not found`
Install NetworkManager:

```bash
sudo apt install network-manager
```

### No networks appear
- Confirm Wi-Fi is enabled: `nmcli radio wifi`.
- Check the adapter: `nmcli device status`.
- Check airplane mode and hardware Wi-Fi switch.
- Try `nmcli device wifi rescan` and then `nmcli device wifi list`.
- Some drivers or managed devices restrict scanning.

### `No Wi-Fi device found` / permission or service issue
Check NetworkManager:

```bash
systemctl status NetworkManager
```

Do not run the whole application with `sudo` as a first workaround. Running desktop GUI apps as root can create display and file-permission problems.

### QR dependency missing
Activate the virtual environment and run:

```bash
pip install 'qrcode[pil]'
```

## Notes

- Signal values are driver/NetworkManager estimates, not calibrated measurements.
- The scanner groups multiple access points with the same SSID and displays the strongest/connected one as the summary.
- History is stored locally and capped at the latest 500 scan snapshots.