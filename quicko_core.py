#!/usr/bin/env python3
"""Quicko core logic (no GUI): tool lookup, presets, command building and output parsing."""
import re
import shutil
import subprocess

PRESETS = {
    "Smooth - 1080p, 60 fps": {"max_size": 1920, "bitrate": "8M", "fps": 60, "codec": "h264"},
    "Sharp - 1440p, 60 fps": {"max_size": 2560, "bitrate": "16M", "fps": 60, "codec": "h264"},
    "4K - needs a strong phone and a good USB cable": {"max_size": 3840, "bitrate": "32M", "fps": 60, "codec": "h265"},
}


def find_tool(name):
    """Return the full path of adb/scrcpy, or None if it is not installed."""
    return shutil.which(name)


def build_scrcpy_cmd(scrcpy, serial, preset, audio=True, screen_off=False, stay_awake=True):
    """Build the scrcpy command line for the chosen settings."""
    cmd = [scrcpy]
    if serial:
        cmd += ["--serial", serial]
    cmd += [
        "--max-size", str(preset["max_size"]),
        "--video-bit-rate", preset["bitrate"],
        "--max-fps", str(preset["fps"]),
        "--video-codec", preset["codec"],
    ]
    if not audio:
        cmd.append("--no-audio")
    if screen_off:
        cmd.append("--turn-screen-off")
    if stay_awake:
        cmd.append("--stay-awake")
    return cmd


def parse_devices(adb_output):
    """Parse `adb devices` output into a list of (serial, state)."""
    devices = []
    for line in adb_output.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2:
            devices.append((parts[0], parts[1]))
    return devices


def parse_phone_ip(route_output):
    """Find the phone's Wi-Fi IP in `adb shell ip route` output."""
    match = re.search(r"src (\d+\.\d+\.\d+\.\d+)", route_output)
    return match.group(1) if match else None


def run(cmd, timeout=15):
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return (result.stdout + result.stderr).strip()
