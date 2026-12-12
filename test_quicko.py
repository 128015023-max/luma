import unittest
from quicko_core import PRESETS, build_scrcpy_cmd, parse_devices, parse_phone_ip


class QuickoTests(unittest.TestCase):
    def test_parse_devices(self):
        out = "List of devices attached\nABC123\tdevice\n192.168.1.5:5555\toffline\n"
        self.assertEqual(parse_devices(out), [("ABC123", "device"), ("192.168.1.5:5555", "offline")])

    def test_parse_phone_ip(self):
        out = "192.168.1.0/24 dev wlan0 proto kernel scope link src 192.168.1.42"
        self.assertEqual(parse_phone_ip(out), "192.168.1.42")
        self.assertIsNone(parse_phone_ip("nothing here"))

    def test_4k_command(self):
        preset = PRESETS["4K - needs a strong phone and a good USB cable"]
        cmd = build_scrcpy_cmd("scrcpy", "ABC123", preset, audio=False, screen_off=True)
        self.assertIn("3840", cmd)
        self.assertIn("--no-audio", cmd)
        self.assertIn("--turn-screen-off", cmd)
        self.assertEqual(cmd[1:3], ["--serial", "ABC123"])


if __name__ == "__main__":
    unittest.main()
