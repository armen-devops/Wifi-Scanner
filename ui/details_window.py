import customtkinter as ctk
from tkinter import filedialog, messagebox
from utils.qr_generator import save_qr
from core.scanner import frequency_band, signal_quality, encryption_summary, get_connection_info


class DetailsWindow(ctk.CTkToplevel):
    def __init__(self, master, network):
        super().__init__(master)
        self.network = network
        self.title(f"Network details — {network['ssid']}")
        self.geometry("600x700")
        self.minsize(520, 560)
        self.transient(master)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text=network["ssid"], font=ctk.CTkFont(size=22, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(self, text="Network and access-point information",
                     text_color="gray").grid(row=0, column=0, sticky="w", padx=22, pady=(52, 8))

        body = ctk.CTkScrollableFrame(self)
        body.grid(row=1, column=0, sticky="nsew", padx=16, pady=8)
        best = network["best"]
        rows = [
            ("Status", "Connected" if network["active"] else "Available"),
            ("Signal", f"{network['signal']}% · {signal_quality(network['signal'])}"),
            ("Security", network["security"] if network["secure"] else "Open network"),
            ("Authentication / cipher", encryption_summary(best["flags"])),
            ("Band", frequency_band(best["frequency"])),
            ("Channel", best["channel"] or "Unknown"),
            ("Frequency", f"{best['frequency']} MHz" if best["frequency"] else "Unknown"),
            ("Advertised rate", best["rate"] or "Unknown"),
            ("Wi-Fi mode", best["mode"] or "Unknown"),
            ("BSSID", best["bssid"] or "Unknown"),
            ("Access points", str(len(network["access_points"]))),
        ]
        for label, value in rows:
            line = ctk.CTkFrame(body, fg_color="transparent")
            line.pack(fill="x", padx=8, pady=5)
            ctk.CTkLabel(line, text=label, width=190, anchor="w",
                         text_color="gray").pack(side="left")
            ctk.CTkLabel(line, text=value, anchor="w", wraplength=320).pack(
                side="left", fill="x", expand=True)

        ctk.CTkLabel(body, text="Detected access points",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=8, pady=(18, 6))
        for ap in network["access_points"]:
            ctk.CTkLabel(
                body,
                text=f"{ap['bssid']}  ·  {ap['signal']}%  ·  ch {ap['channel']}  ·  "
                     f"{frequency_band(ap['frequency'])}" +
                     ("  ·  Connected" if ap["active"] else ""),
                anchor="w", wraplength=490
            ).pack(fill="x", padx=8, pady=4)

        if network["active"] and best["device"]:
            info = get_connection_info(best["device"])
            if info:
                ctk.CTkLabel(body, text="Current connection",
                             font=ctk.CTkFont(size=16, weight="bold")).pack(
                    anchor="w", padx=8, pady=(18, 6))
                for label, value in (
                    ("Interface MAC", info.get("mac")),
                    ("IP address", ", ".join(info.get("ip", []))),
                    ("Gateway", info.get("gateway")),
                    ("DNS", ", ".join(info.get("dns", []))),
                    ("Connection profile", info.get("profile")),
                ):
                    if value:
                        ctk.CTkLabel(body, text=f"{label}:  {value}", anchor="w",
                                     wraplength=490).pack(fill="x", padx=8, pady=3)

        share = ctk.CTkFrame(self)
        share.grid(row=2, column=0, sticky="ew", padx=16, pady=(4, 16))
        share.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(share, text="Create a Wi-Fi QR code",
                     font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(12, 4))
        ctk.CTkLabel(share, text="Enter the password yourself. The app does not read saved passwords.",
                     text_color="gray", wraplength=480).grid(
            row=1, column=0, columnspan=2, sticky="w", padx=12, pady=(0, 8))
        self.password = ctk.CTkEntry(share, placeholder_text="Wi-Fi password", show="•")
        self.password.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        ctk.CTkButton(share, text="Save QR image", command=self.make_qr, width=140).grid(
            row=2, column=1, padx=(0, 12), pady=(0, 12))

    def make_qr(self):
        net = self.network
        if net["secure"] and not self.password.get():
            messagebox.showwarning("Password required", "Enter the network password to create its QR code.", parent=self)
            return
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".png",
            filetypes=[("PNG image", "*.png")],
            initialfile="wifi-network-qr.png"
        )
        if not path:
            return
        try:
            save_qr(path, net["ssid"], self.password.get(), net["security"])
            messagebox.showinfo("QR code saved", f"Saved QR image to:\n{path}", parent=self)
        except Exception as exc:
            messagebox.showerror("QR code error", str(exc), parent=self)
