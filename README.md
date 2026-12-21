# NetScope — Wi-Fi Scanner for Linux

A modern Wi-Fi network scanner for Linux, built with **Python** and **CustomTkinter**.

NetScope uses NetworkManager's `nmcli` utility to discover and display nearby Wi-Fi networks without connecting to them. It features real-time scanning, network filtering, signal monitoring, scan history, data export, and Wi-Fi QR code generation.

Designed with performance in mind, NetScope uses background threads, throttled UI updates, and tab-aware scanning to provide a smooth desktop experience.

## 📸 Screenshots

### Main Dashboard — Dark Theme

![NetScope Dark Theme Dashboard](screenshot/Dark_Theme_Dashboard.jpg)

### Main Dashboard — Light Theme

![NetScope Light Theme Dashboard](screenshot/Light_Theme_Dashboard.jpg)

### Scan History

![NetScope Scan History](screenshot/Scan_History.jpg)

## ✨ Features

- **Passive Wi-Fi Discovery** — Discover nearby wireless networks using NetworkManager without connecting to them.
- **Automatic Scanning** — Periodically refresh network information with a configurable interval (default: 8 seconds).
- **Signal Quality** — Display signal strength with readable quality indicators, from Excellent to Very Weak.
- **Frequency Band Detection** — Identify 2.4 GHz, 5 GHz, and 6 GHz networks.
- **Network Details** — View SSID, BSSID, channel, frequency, connection rate, encryption information, and connection status.
- **Search and Filtering** — Search by SSID or BSSID and filter networks by frequency band or security type.
- **Network Sorting** — Sort discovered networks by signal strength or network name.
- **Signal History** — Track recent signal readings over the last 30 seconds.
- **Persistent Scan History** — Store up to 500 recent scan snapshots locally.
- **Data Export** — Export current scan results to CSV or JSON.
- **Wi-Fi QR Code Generator** — Generate a Wi-Fi QR code using a password manually entered by the user.
- **Dark and Light Themes** — Switch between Dark, Light, and System appearance modes.
- **Optimized Dark Theme** — Includes a custom darker color palette for comfortable viewing.
- **Non-Blocking Interface** — Background workers handle scanning and file operations while UI updates remain on the main thread.
- **Tab-Aware Scanning** — Automatic scanning pauses while the Scan History tab is active, preventing unnecessary UI updates and lag.

## 🔒 Privacy & Scope

NetScope is designed exclusively for passive Wi-Fi network discovery.

### What NetScope does NOT do

- Attempt to connect to discovered Wi-Fi networks.
- Capture or analyze wireless network traffic.
- Deauthenticate wireless clients.
- Perform password cracking or other wireless attacks.
- Read passwords stored by NetworkManager.

### What NetScope does

- Display nearby network names (SSID), BSSIDs, signal levels, and security types.
- Export currently displayed scan information to CSV or JSON.
- Generate Wi-Fi QR codes using passwords manually entered by the user.

**Note:** Use NetScope only in environments where you have permission to scan wireless networks.

## 🛠️ Requirements

| Component | Requirement |
|---|---|
| Operating System | Ubuntu 22.04+ or compatible Linux distribution |
| Python | 3.10 or newer |
| NetworkManager | Installed and running |
| nmcli | Available in system PATH |
| Tkinter | `python3-tk` |
| CustomTkinter | Installed through `requirements.txt` |
| QR Code Support | Optional: `qrcode[pil]` |

## 📦 Installation

### 1. Install system dependencies

```bash
sudo apt update
sudo apt install -y network-manager python3-tk python3-venv git
```

### 2. Start NetworkManager

```bash
sudo systemctl enable --now NetworkManager
```

Verify that NetworkManager is running:

```bash
nmcli general status
```

### 3. Clone the repository

Replace `<repo-url>` with your actual GitHub repository URL.

```bash
git clone <repo-url>
cd wifi-scanner
```

### 4. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 5. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Launch NetScope

```bash
python main.py
```

## 🚀 How to Use

### Live Scanner

- Launch the application using `python main.py`.
- Click **Scan Now** to perform an immediate scan.
- Alternatively, enable automatic scanning to refresh network information periodically.
- The default refresh interval is 8 seconds.

### Scan History

- Open the **Scan History** tab.
- Browse previously recorded network scans.
- Automatic scanning pauses while this tab is active.
- Return to **Live Scanner** to resume automatic scanning.

### Search and Filtering

- Search for networks using their SSID or BSSID.
- Filter networks by frequency band:
  - 2.4 GHz
  - 5 GHz
  - 6 GHz
- Filter networks by security status:
  - Secured
  - Open

### Network Details

Click the **Details** button next to a discovered network to view additional information, including:

- SSID and BSSID.
- Signal strength and quality.
- Frequency band and channel.
- Connection rate.
- Security and encryption information.
- Current connection status.

### Wi-Fi QR Code Generation

1. Open the network details window.
2. Enter the Wi-Fi password manually.
3. Click **Save QR Image**.
4. The application generates a PNG image containing the standard Wi-Fi QR payload.

### Export Scan Results

Use the export options to save the current scan results:

- **Export CSV** — Save network information in CSV format.
- **Export JSON** — Save network information in JSON format.

### Appearance Settings

Use the Theme switch in the sidebar to select:

- Dark
- Light
- System

The custom darker theme is the default appearance.

### Refresh Interval

Choose the automatic scanning interval from the sidebar:

- 5 seconds
- 8 seconds
- 15 seconds
- 30 seconds

## 🏗️ Project Structure

```text
wifi-scanner/
│
├── core/
│   ├── scanner.py          # Wi-Fi discovery using nmcli
│   └── history.py          # Persistent scan history
│
├── ui/
│   ├── main_window.py      # Main application interface
│   └── details_window.py   # Network details window
│
├── utils/
│   ├── exporter.py         # CSV and JSON export utilities
│   └── qr_generator.py     # Wi-Fi QR code generation
│
├── screenshot/
│   ├── Dark_Theme_Dashboard.jpg
│   ├── Light_Theme_Dashboard.jpg
│   └── Scan_History.jpg
│
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md
└── .gitignore
```

## ⚙️ How It Works

### `core/scanner.py`

Responsible for discovering nearby wireless networks.

- Executes `nmcli dev wifi list`.
- Parses NetworkManager's terse output.
- Applies a 4-second scan throttle to avoid excessive requests.
- Returns structured network information, including SSID, BSSID, signal strength, frequency, channel, and security.

### `core/history.py`

Handles persistent scan history.

- Saves scan snapshots to a local JSON file.
- Performs disk operations asynchronously.
- Keeps the most recent 500 snapshots.
- Helps prevent disk I/O from blocking the graphical interface.

### `ui/main_window.py`

Contains the main CustomTkinter interface.

- Displays discovered networks and summary statistics.
- Handles search, filtering, sorting, and theme switching.
- Manages background scan workers and the result queue.
- Processes UI updates on the main thread.
- Uses tab-aware refresh management to pause automatic scanning when viewing history.
- Maintains recent signal readings in memory.

### `ui/details_window.py`

Displays detailed information about individual wireless networks and provides access to Wi-Fi QR code generation.

### `utils/exporter.py`

Provides CSV and JSON export functionality for the current scan results.

### `utils/qr_generator.py`

Creates standard Wi-Fi QR payloads and saves generated QR codes as PNG images.

### `main.py`

Application entry point responsible for launching the Wi-Fi Scanner interface.

## 🎨 Interface Design

NetScope includes a custom interface with Dark and Light themes.

The default Dark Theme uses a darker color palette:

| Element | Color |
|---|---|
| Main background | `#0b0d10` |
| Button highlights | `#2a5f8a` |
| Strong signal indicator | `#1a7a4a` |
| Medium signal indicator | `#8a6d1e` |
| Weak signal indicator | `#8c3a32` |

The interface is designed to keep network information readable while minimizing unnecessary visual distractions.

## 🔧 Troubleshooting

| Problem | Possible Cause | Solution |
|---|---|---|
| `nmcli` was not found | NetworkManager is not installed | Install it using `sudo apt install network-manager`. |
| No networks appear | Wi-Fi is disabled or the adapter is unavailable | Check `nmcli device status` and `nmcli radio wifi`. |
| Wi-Fi scanning fails | NetworkManager cannot access the wireless adapter | Check adapter availability and NetworkManager status. |
| UI lags when switching to Scan History | An outdated UI implementation may still be refreshing scanner widgets | Ensure you are using the updated `main_window.py` with tab-aware refresh handling. |
| QR generation fails | QR dependency is missing | Run `pip install 'qrcode[pil]'` inside the virtual environment. |
| History file is not updating | Directory permissions or file access issues | Check permissions for `~/.local/share/wifi-scanner/`. |

### Check Wi-Fi status

```bash
nmcli device status
nmcli radio wifi
```

If Wi-Fi is disabled, you can enable the radio with:

```bash
nmcli radio wifi on
```

### Check NetworkManager

```bash
sudo systemctl status NetworkManager
```

### Check scan history directory

```bash
mkdir -p ~/.local/share/wifi-scanner
chmod 755 ~/.local/share/wifi-scanner
```

### Reset scan history

To start with an empty history:

```bash
rm ~/.local/share/wifi-scanner/history.json
```

## 📝 Additional Notes

- **Signal estimates:** Signal percentages are provided by NetworkManager and should not be treated as calibrated dBm measurements.
- **Multiple access points:** Networks with the same SSID may be grouped together. The strongest or currently connected access point is used for the summary.
- **History storage:** Scan history is stored locally at `~/.local/share/wifi-scanner/history.json`.
- **Refresh interval:** The automatic refresh interval can be changed between 5, 8, 15, and 30 seconds.
- **QR code generation:** QR codes are generated only from passwords manually entered by the user.

## 🤝 Contributing

Contributions, suggestions, and bug reports are welcome!

If you would like to improve NetScope:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test your implementation.
5. Submit a pull request.

## 📄 License

Add your preferred open-source license here (for example, MIT) and include the corresponding `LICENSE` file in the repository.

---

**NetScope — A faster, smoother, and more informative way to discover nearby Wi-Fi networks on Linux.** 📡

If you find the project useful, consider giving it a ⭐ on GitHub!