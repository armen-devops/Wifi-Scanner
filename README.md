NetScope — Wi‑Fi Scanner for Linux

A CustomTkinter desktop application that shows nearby Wi‑Fi networks using NetworkManager’s nmcli.
All heavy work runs in background threads, UI redraws are throttled, and the scan‑history tab no longer stalls the UI when you switch to it.

📸 Screenshots
Main Dashboard (Dark Theme)

![Dark Theme Dashboard of Wifi Scanner](screenshot/Dark_Theme_Dashboard.jpg)

Main Dashboard (Light Theme)

![Light Theme Dashboard of Wifi Scanner](screenshot/Light_Theme_Dashboard.jpg)

Scan History

![Scan History of Wifi Scanner](screenshot/Scan_History.jpg)

Features
Passive discovery – reads nmcli output, never connects to networks.
Periodic scans with configurable interval (default 8 s).
Signal quality (Excellent → Very weak) and band (2.4 GHz, 5 GHz, 6 GHz).
Detailed per‑network view – BSSID, channel, rate, encryption summary, current connection info.
Search & filter – by SSID/BSSID, 2.4 / 5 / 6 GHz, secured/open.
Sorting – by signal strength or name.
Signal history – keeps the last 30 seconds of signal readings in memory.
Persistent snapshots – ~/.local/share/wifi-scanner/history.json stores up to 500 recent scans.
Export – CSV or JSON of the current scan.
QR code – generate a Wi‑Fi QR image from a password you type.
Dark theme – custom “even darker” palette for a more comfortable night‑time experience.
Non‑blocking UI – UI updates are done on the main thread; background threads only queue results.
Tab‑aware auto‑refresh – scanning pauses while you view the Scan history tab, eliminating UI lag.
Privacy & Scope

NetScope is a passive discovery tool. It does not:

Attempt to connect to any network.
Capture or analyse Wi‑Fi traffic.
Deauthenticate clients or perform any kind of “cracking”.
Read passwords stored by NetworkManager.

It does:

Show network names, BSSIDs, signal levels, and security type.
Export the current scan to CSV/JSON (contains only the data shown in the UI).
Generate a QR code only from a password you manually type.

Use it only in environments where you have permission to scan Wi‑Fi networks.

Requirements
Item	Minimum version
OS	Ubuntu 22.04 or newer (any Linux with NetworkManager)
Python	3.10+
NetworkManager (nmcli)	installed and running
Tkinter	python3-tk (Ubuntu package)
QR code support	optional – qrcode[pil] (installed via requirements.txt)
Installation
bash
# 1️⃣ System packages
sudo apt update
sudo apt install -y network-manager python3-tk python3-venv

# 2️⃣ Verify NetworkManager is active
sudo systemctl enable --now NetworkManager

# 3️⃣ Clone / copy the project folder (replace <repo-url> with your actual repo)
git clone <repo-url>
cd wifi-scanner

# 4️⃣ Set up a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 5️⃣ Install Python dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

Note: The qrcode[pil] extra is included in requirements.txt. If you only need the scanner (no QR feature), you can skip installing it, but the app will still work.

How It Works
core/scanner.py
Calls nmcli (dev wifi list) and parses the terse output.
Uses a 4‑second throttle so rapid consecutive scans don’t hammer the driver.
Returns a list of dictionaries (SSID, signal, security, …).
core/history.py
Writes each scan to history.json asynchronously in a background thread, so the UI never blocks on disk I/O.
Caps the file at the most recent 500 snapshots.
ui/main_window.py
Main UI built with CustomTkinter.
Tracks the active view (scanner vs. history) – auto‑refresh pauses while the history tab is visible.
Background thread (_process_queue) receives scan results from the worker thread and updates the list, stats, and signal‑history cache only when the scanner view is active.
Optimised colour palette for a darker experience (window background 
#0b0d10, button highlights 
#2a5f8a, signal indicators 
#1a7a4a, 
#8a6d1e, 
#8c3a32).
utils/exporter.py – CSV/JSON writers.
utils/qr_generator.py – builds a standard Wi‑Fi QR payload and saves a PNG.
ui/details_window.py – per‑network detail window with QR creation.
main.py – launches the WiFiScannerApp.
How to Use
Start the app
bash
   python main.py
Live scanner – click ↻ Scan now or let the auto‑refresh run (default 8 s).
Scan history – click ◷ Scan history. While this tab is open the background scan thread is paused, so you can browse history without UI stutter. Switch back to Live scanner to resume scanning.
Search / filter – type in the search box, choose a band or security filter, and pick a sort mode (Signal or Name).
Details – press Details on any row to open a richer view; you can also create a QR code by entering the password and pressing Save QR image.
Export – use Export CSV or Export JSON to save the current scan.
Appearance – use the Theme switch in the sidebar to toggle Dark / Light / System. The “even darker” dark theme is the default.
Troubleshooting
Symptom	Likely cause	Fix
nmcli was not found	NetworkManager not installed or not in $PATH	sudo apt install network-manager
No networks appear	Wi‑Fi disabled, airplane mode, or driver restriction	nmcli radio wifi → enable; check hardware switch
Scan fails with “NetworkManager command failed”	nmcli returns an error (e.g., no wireless device)	Verify nmcli device status; ensure the adapter is present and not blocked
UI lags when switching to Scan history	Background scan thread still running	Ensure you are using the updated main_window.py (tab‑aware auto‑refresh).
QR generation error “Install the QR dependency …”	qrcode[pil] not installed	Activate the venv and run pip install 'qrcode[pil]'
History file not updating	Permissions issue on ~/.local/share/wifi-scanner/	Ensure the directory exists and is writable: mkdir -p ~/.local/share/wifi-scanner && chmod 755 ~/.local/share/wifi-scanner
Notes
Signal estimates – values come from NetworkManager; they are not calibrated to a specific dBm scale.
Multiple APs with same SSID – the UI groups them; the “best” AP (strongest signal or currently connected) is shown in the summary.
History file – stored locally; you can delete it to start fresh: rm ~/.local/share/wifi-scanner/history.json.
Auto‑refresh interval – adjust via the Refresh interval dropdown in the sidebar (5 s, 8 s, 15 s, 30 s).

Enjoy a faster, smoother, and darker Wi‑Fi scanner! If you have suggestions or find a bug, feel free to open an issue or submit a pull request. Happy scanning! 