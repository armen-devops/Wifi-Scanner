import threading
import queue
from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk

from core.scanner import scan_networks, signal_quality, frequency_band
from core.history import record_scan, load_history
from utils.exporter import export_csv, export_json
from ui.details_window import DetailsWindow

ctk.set_default_color_theme("blue")
ctk.set_appearance_mode("dark")


class WiFiScannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Wi-Fi Scanner")
        self.geometry("1120x760")
        self.minsize(900, 620)
        self.configure(fg_color=("#f4f6fa", "#0b0d10"))

        self.networks = []
        self.previous_ssids = set()
        self.scan_queue = queue.Queue()
        self.scanning = False
        self.auto_refresh = True
        self.refresh_seconds = 8
        self.last_scan_time = None
        self.sort_mode = "Signal"
        self.current_view = "scanner"
        self.search_var = ctk.StringVar()
        self.band_var = ctk.StringVar(value="All bands")
        self.security_var = ctk.StringVar(value="All security")
        self.theme_var = ctk.StringVar(value="Dark")

        self._build_ui()
        self.after(150, self._process_queue)
        self.after(1000, self._auto_refresh_tick)
        self.start_scan(rescan=True)

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        ctk.CTkLabel(sidebar, text="◉  NETSCOPE", font=ctk.CTkFont(size=21, weight="bold")).pack(
            anchor="w", padx=22, pady=(26, 4))
        ctk.CTkLabel(sidebar, text="WIRELESS ANALYSIS", text_color="gray",
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=24, pady=(0, 28))
        
        self.nav_scan = ctk.CTkButton(sidebar, text="⌁   Live scanner", anchor="w",
                                      command=self.show_scanner)
        self.nav_scan.pack(fill="x", padx=14, pady=5)
        
        self.nav_history = ctk.CTkButton(sidebar, text="◷   Scan history", anchor="w",
                                         fg_color="transparent", text_color=("gray20", "gray85"),
                                         command=self.show_history)
        self.nav_history.pack(fill="x", padx=14, pady=5)

        ctk.CTkLabel(sidebar, text="PREFERENCES", text_color="gray",
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=24, pady=(34, 8))
        ctk.CTkLabel(sidebar, text="Appearance", anchor="w").pack(fill="x", padx=22)
        ctk.CTkOptionMenu(sidebar, values=["Dark", "Light", "System"],
                          variable=self.theme_var, command=ctk.set_appearance_mode).pack(
            fill="x", padx=18, pady=(6, 12))
        self.auto_switch = ctk.CTkSwitch(sidebar, text="Auto refresh",
                                         command=self.toggle_auto_refresh)
        self.auto_switch.select()
        self.auto_switch.pack(anchor="w", padx=22, pady=8)
        ctk.CTkLabel(sidebar, text="Refresh interval", anchor="w").pack(fill="x", padx=22, pady=(12, 0))
        self.interval_menu = ctk.CTkOptionMenu(
            sidebar, values=["5 sec", "8 sec", "15 sec", "30 sec"],
            command=self.change_interval)
        self.interval_menu.set("8 sec")
        self.interval_menu.pack(fill="x", padx=18, pady=6)
        ctk.CTkLabel(sidebar, text="Optimized async scanner\nNon-blocking updates & caching.",
                     text_color="gray", justify="left", wraplength=175).pack(
            side="bottom", anchor="w", padx=20, pady=22)

        self.main = ctk.CTkFrame(self, fg_color="transparent")
        self.main.grid(row=0, column=1, sticky="nsew", padx=26, pady=22)
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(self.main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Wi-Fi Scanner",
                     font=ctk.CTkFont(size=29, weight="bold")).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Discover and monitor nearby wireless networks",
                     text_color="gray").grid(row=1, column=0, sticky="w", pady=(3, 0))
        self.scan_button = ctk.CTkButton(header, text="↻  Scan now", width=130,
                                         command=lambda: self.start_scan(rescan=True))
        self.scan_button.grid(row=0, column=1, rowspan=2, padx=(12, 0))

        stats = ctk.CTkFrame(self.main, fg_color="transparent")
        stats.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        for i in range(3):
            stats.grid_columnconfigure(i, weight=1)
        self.stat_total = self._stat_card(stats, 0, "VISIBLE NETWORKS", "—")
        self.stat_connected = self._stat_card(stats, 1, "CONNECTED", "—")
        self.stat_best = self._stat_card(stats, 2, "STRONGEST SIGNAL", "—")

        filters = ctk.CTkFrame(self.main, fg_color="transparent")
        filters.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        filters.grid_columnconfigure(0, weight=1)
        self.search_entry = ctk.CTkEntry(filters, textvariable=self.search_var,
                                         placeholder_text="Search network name or BSSID…")
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.search_var.trace_add("write", lambda *_: self.render_networks())
        ctk.CTkOptionMenu(filters, variable=self.band_var,
                          values=["All bands", "2.4 GHz", "5 GHz", "6 GHz"],
                          width=125, command=lambda _: self.render_networks()).grid(row=0, column=1, padx=4)
        ctk.CTkOptionMenu(filters, variable=self.security_var,
                          values=["All security", "Secured", "Open"],
                          width=135, command=lambda _: self.render_networks()).grid(row=0, column=2, padx=4)
        ctk.CTkOptionMenu(filters, values=["Signal", "Name"],
                          width=105, command=self.change_sort).grid(row=0, column=3, padx=(4, 0))

        self.content = ctk.CTkFrame(self.main, corner_radius=14)
        self.content.grid(row=3, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(self.content, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=18, pady=(15, 8))
        ctk.CTkLabel(top, text="Nearby networks",
                     font=ctk.CTkFont(size=17, weight="bold")).pack(side="left")
        self.updated_label = ctk.CTkLabel(top, text="Waiting for scan…", text_color="gray")
        self.updated_label.pack(side="right")
        self.network_list = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        self.network_list.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        footer = ctk.CTkFrame(self.main, fg_color="transparent")
        footer.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        self.status_label = ctk.CTkLabel(footer, text="Ready", text_color="gray")
        self.status_label.pack(side="left")
        ctk.CTkButton(footer, text="Export CSV", width=105,
                      command=lambda: self.export("csv")).pack(side="right", padx=(8, 0))
        ctk.CTkButton(footer, text="Export JSON", width=105,
                      fg_color=("gray75", "gray25"), text_color=("gray10", "white"),
                      command=lambda: self.export("json")).pack(side="right")

    def _stat_card(self, parent, column, title, value):
        card = ctk.CTkFrame(parent, corner_radius=12)
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 8, 8))
        ctk.CTkLabel(card, text=title, text_color="gray",
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=16, pady=(13, 2))
        label = ctk.CTkLabel(card, text=value,
                             font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(anchor="w", padx=16, pady=(0, 13))
        return label

    def show_scanner(self):
        self.current_view = "scanner"
        self.nav_scan.configure(fg_color=("#2a5f8a", "#14354f"))
        self.nav_history.configure(fg_color="transparent", text_color=("gray20", "gray85"))
        self.content.grid()
        self.render_networks()

    def show_history(self):
        self.current_view = "history"
        self.nav_history.configure(fg_color=("#2a5f8a", "#14354f"))
        self.nav_scan.configure(fg_color="transparent", text_color=("gray20", "gray85"))
        
        for child in self.network_list.winfo_children():
            child.destroy()
        ctk.CTkLabel(self.network_list, text="Recent scan history",
                     font=ctk.CTkFont(size=19, weight="bold")).pack(anchor="w", padx=12, pady=12)
        history = load_history(100)
        if not history:
            ctk.CTkLabel(self.network_list, text="No scan history yet.", text_color="gray").pack(pady=25)
            return
        for item in reversed(history):
            card = ctk.CTkFrame(self.network_list)
            card.pack(fill="x", padx=8, pady=5)
            ctk.CTkLabel(card, text=item["timestamp"],
                         font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=12, pady=(9, 3))
            summary = "   •   ".join(f"{n['ssid']} ({n['signal']}%)" for n in item["networks"][:5])
            ctk.CTkLabel(card, text=summary or "No visible networks",
                         text_color="gray", wraplength=700).pack(anchor="w", padx=12, pady=(0, 9))

    def start_scan(self, rescan=False):
        if self.scanning:
            return
        self.scanning = True
        self.scan_button.configure(state="disabled", text="Scanning…")
        self.status_label.configure(text="Scanning nearby networks…")
        def job():
            try:
                result = scan_networks(rescan=rescan)
                self.scan_queue.put(("ok", result))
            except Exception as exc:
                self.scan_queue.put(("error", str(exc)))
        threading.Thread(target=job, daemon=True).start()

    def _process_queue(self):
        try:
            while True:
                kind, payload = self.scan_queue.get_nowait()
                self.scanning = False
                self.scan_button.configure(state="normal", text="↻  Scan now")
                if kind == "error":
                    self.status_label.configure(text="Scan failed")
                    continue
                now = datetime.now()
                new_ssids = {n["ssid"] for n in payload}
                appeared = new_ssids - self.previous_ssids if self.previous_ssids else set()
                self.previous_ssids = new_ssids
                self.networks = payload
                self.last_scan_time = now
                record_scan(payload)
                
                if self.current_view == "scanner":
                    self._update_stats()
                    self.render_networks()
                    self.updated_label.configure(text=f"Updated {now.strftime('%H:%M:%S')}")
                    
                self.status_label.configure(
                    text=f"{len(payload)} networks detected" +
                         (f" · {len(appeared)} new" if appeared else ""))
        except queue.Empty:
            pass
        self.after(250, self._process_queue)

    def _update_stats(self):
        connected = [n for n in self.networks if n["active"]]
        best = max(self.networks, key=lambda n: n["signal"], default=None)
        self.stat_total.configure(text=str(len(self.networks)))
        self.stat_connected.configure(text=str(len(connected)))
        self.stat_best.configure(text=f"{best['signal']}%" if best else "—")

    def render_networks(self):
        if not hasattr(self, "network_list") or self.current_view != "scanner":
            return
        for child in self.network_list.winfo_children():
            child.destroy()
        query = self.search_var.get().strip().lower()
        band_filter = self.band_var.get()
        security_filter = self.security_var.get()
        items = []
        for net in self.networks:
            ap = net["best"]
            if query and query not in net["ssid"].lower() and query not in ap["bssid"].lower():
                continue
            if band_filter != "All bands" and frequency_band(ap["frequency"]) != band_filter:
                continue
            if security_filter == "Secured" and not net["secure"]:
                continue
            if security_filter == "Open" and net["secure"]:
                continue
            items.append(net)
        if self.sort_mode == "Name":
            items.sort(key=lambda n: n["ssid"].lower())
        else:
            items.sort(key=lambda n: (not n["active"], -n["signal"]))

        if not items:
            ctk.CTkLabel(self.network_list, text="No networks match these filters.",
                         text_color="gray").pack(pady=35)
            return
        for net in items:
            self._network_row(net)

    def _network_row(self, net):
        card = ctk.CTkFrame(self.network_list, corner_radius=10)
        card.pack(fill="x", padx=7, pady=5)
        card.grid_columnconfigure(1, weight=1)
        signal = net["signal"]
        color = "#1a7a4a" if signal >= 65 else "#8a6d1e" if signal >= 35 else "#8c3a32"
        ctk.CTkLabel(card, text="●", text_color=color,
                     font=ctk.CTkFont(size=22)).grid(row=0, column=0, rowspan=2, padx=(14, 8), pady=10)
        title = net["ssid"] + ("   ✓ Connected" if net["active"] else "")
        ctk.CTkLabel(card, text=title, anchor="w",
                     font=ctk.CTkFont(size=14, weight="bold" if net["active"] else "normal")).grid(
            row=0, column=1, sticky="ew", pady=(10, 1))
        ap = net["best"]
        detail = f"{net['security'] if net['secure'] else 'Open'}  ·  {frequency_band(ap['frequency'])}  ·  Ch {ap['channel'] or '—'}  ·  {len(net['access_points'])} AP(s)"
        ctk.CTkLabel(card, text=detail, anchor="w", text_color="gray",
                     font=ctk.CTkFont(size=11)).grid(row=1, column=1, sticky="ew", pady=(0, 10))
        right = ctk.CTkFrame(card, fg_color="transparent")
        right.grid(row=0, column=2, rowspan=2, padx=12)
        ctk.CTkLabel(right, text=f"{signal}%", font=ctk.CTkFont(size=17, weight="bold")).pack()
        ctk.CTkLabel(right, text=signal_quality(signal), text_color="gray",
                     font=ctk.CTkFont(size=10)).pack()
        ctk.CTkButton(card, text="Details", width=80, height=30,
                      command=lambda n=net: DetailsWindow(self, n)).grid(
            row=0, column=3, rowspan=2, padx=(0, 12))

    def export(self, kind):
        if not self.networks:
            messagebox.showinfo("Nothing to export", "Run a scan before exporting.", parent=self)
            return
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=f".{kind}",
            filetypes=[("CSV file", "*.csv")] if kind == "csv" else [("JSON file", "*.json")],
            initialfile=f"wifi-scan-{datetime.now():%Y%m%d-%H%M%S}.{kind}"
        )
        if not path:
            return
        try:
            (export_csv if kind == "csv" else export_json)(path, self.networks)
            messagebox.showinfo("Export complete", f"Saved scan results to:\n{path}", parent=self)
        except Exception as exc:
            messagebox.showerror("Export failed", str(exc), parent=self)

    def toggle_auto_refresh(self):
        self.auto_refresh = bool(self.auto_switch.get())

    def change_interval(self, value):
        self.refresh_seconds = int(value.split()[0])

    def change_sort(self, value):
        self.sort_mode = value
        self.render_networks()

    def _auto_refresh_tick(self):
        if self.auto_refresh and not self.scanning and self.current_view == "scanner":
            self.start_scan(rescan=False)
        self.after(self.refresh_seconds * 1000, self._auto_refresh_tick)