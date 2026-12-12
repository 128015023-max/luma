#!/usr/bin/env python3
"""Quicko - a small desktop app to mirror an Android phone to a laptop.

Quicko is a friendly front-end for scrcpy + adb (both open source). It handles
the fiddly parts: finding the phone, switching USB -> Wi-Fi, and picking
quality presets (up to 4K) so you don't have to remember command-line flags.
"""
import subprocess
import tkinter as tk
from tkinter import ttk

from quicko_core import (PRESETS, build_scrcpy_cmd, find_tool, parse_devices,
                         parse_phone_ip, run)


class QuickoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Quicko - phone to laptop mirroring")
        self.geometry("560x520")
        self.adb = find_tool("adb")
        self.scrcpy = find_tool("scrcpy")
        self.proc = None
        self._build_ui()
        self.refresh_devices()

    def _build_ui(self):
        pad = {"padx": 10, "pady": 4}
        ttk.Label(self, text="Quicko", font=("Segoe UI", 20, "bold")).pack(anchor="w", **pad)

        row = ttk.Frame(self); row.pack(fill="x", **pad)
        ttk.Label(row, text="Phone").pack(side="left")
        self.device = ttk.Combobox(row, state="readonly", width=34)
        self.device.pack(side="left", padx=6)
        ttk.Button(row, text="Refresh", command=self.refresh_devices).pack(side="left")

        row = ttk.Frame(self); row.pack(fill="x", **pad)
        ttk.Label(row, text="Quality").pack(side="left")
        self.preset = ttk.Combobox(row, state="readonly", values=list(PRESETS), width=44)
        self.preset.current(0)
        self.preset.pack(side="left", padx=6)

        self.audio = tk.BooleanVar(value=True)
        self.screen_off = tk.BooleanVar(value=False)
        self.stay_awake = tk.BooleanVar(value=True)
        opts = ttk.Frame(self); opts.pack(fill="x", **pad)
        ttk.Checkbutton(opts, text="Phone audio", variable=self.audio).pack(side="left")
        ttk.Checkbutton(opts, text="Turn phone screen off", variable=self.screen_off).pack(side="left", padx=10)
        ttk.Checkbutton(opts, text="Keep phone awake", variable=self.stay_awake).pack(side="left")

        box = ttk.LabelFrame(self, text="Wireless")
        box.pack(fill="x", **pad)
        ttk.Button(box, text="Switch USB phone to Wi-Fi", command=self.enable_wireless).grid(row=0, column=0, padx=6, pady=6)
        self.addr = ttk.Entry(box, width=22)
        self.addr.insert(0, "192.168.1.20:5555")
        self.addr.grid(row=0, column=1, padx=6)
        ttk.Button(box, text="Connect by IP", command=self.connect_ip).grid(row=0, column=2, padx=6)

        row = ttk.Frame(self); row.pack(fill="x", **pad)
        self.start_btn = ttk.Button(row, text="Start mirroring", command=self.start)
        self.start_btn.pack(side="left")
        ttk.Button(row, text="Stop", command=self.stop).pack(side="left", padx=6)

        self.log = tk.Text(self, height=12, state="disabled", wrap="word")
        self.log.pack(fill="both", expand=True, **pad)

        if not self.adb or not self.scrcpy:
            self.say("adb and/or scrcpy not found. Install scrcpy (it includes adb) and make sure it is on your PATH. See README.")

    def say(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def refresh_devices(self):
        if not self.adb:
            return
        devices = [d for d in parse_devices(run([self.adb, "devices"])) if d[1] == "device"]
        self.device["values"] = [s for s, _ in devices]
        if devices:
            self.device.current(0)
            self.say(f"Found {len(devices)} phone(s).")
        else:
            self.device.set("")
            self.say("No phone found. Plug it in, enable USB debugging, and tap Allow on the phone.")

    def enable_wireless(self):
        serial = self.device.get()
        if not serial:
            self.say("Connect the phone with USB first, then press this again.")
            return
        ip = parse_phone_ip(run([self.adb, "-s", serial, "shell", "ip", "route"]))
        if not ip:
            self.say("Could not read the phone's Wi-Fi address. Is it on the same Wi-Fi as this laptop?")
            return
        run([self.adb, "-s", serial, "tcpip", "5555"])
        self.say(run([self.adb, "connect", f"{ip}:5555"]))
        self.say("You can unplug the cable now. Press Refresh to see the wireless phone.")
        self.addr.delete(0, "end"); self.addr.insert(0, f"{ip}:5555")

    def connect_ip(self):
        if self.adb:
            self.say(run([self.adb, "connect", self.addr.get().strip()]))
            self.refresh_devices()

    def start(self):
        if not self.scrcpy:
            self.say("scrcpy is not installed.")
            return
        if self.proc and self.proc.poll() is None:
            self.say("Already mirroring.")
            return
        cmd = build_scrcpy_cmd(self.scrcpy, self.device.get(), PRESETS[self.preset.get()],
                               self.audio.get(), self.screen_off.get(), self.stay_awake.get())
        self.say("Running: " + " ".join(cmd))
        self.proc = subprocess.Popen(cmd)

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.say("Stopped.")


if __name__ == "__main__":
    QuickoApp().mainloop()
