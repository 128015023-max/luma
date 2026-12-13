# Luma

A small desktop app that mirrors an Android phone to a laptop, over USB or Wi-Fi, with quality presets up to 4K.

Luma is a friendly front-end for scrcpy and adb (both open source). It does the fiddly parts for you: finding the phone, switching from USB to Wi-Fi, and choosing resolution, bitrate and frame rate.

## Features
- Detects connected phones (USB or wireless)
- One-click button to switch a USB phone to Wi-Fi
- Connect by IP address
- Quality presets: 1080p/60, 1440p/60, 4K (H.265)
- Options: phone audio, turn phone screen off, keep phone awake

## Setup
1. Install Python 3.9 or newer (Tkinter is included).
2. Install scrcpy (it bundles adb) and put it on your PATH. Project page: github.com/Genymobile/scrcpy
3. On the phone, open Settings, About phone, tap Build number 7 times, then turn on USB debugging in Developer options.
4. Run: python luma.py (the logic lives in luma_core.py, the window in luma.py)

## Tips
- For 4K, use a good USB 3 cable and a phone that supports H.265 encoding. 4K over Wi-Fi depends on your router, so use 5 GHz.
- Lag depends on hardware and network. Luma can turn audio off or lower the quality, but it can't make a slow Wi-Fi fast.

## Tests
Run: python -m unittest (tests the command builder and output parsers, no phone needed)

## History
Luma was originally called Quicko. The original version was lost in a PC crash, so this is a fresh rebuild.
