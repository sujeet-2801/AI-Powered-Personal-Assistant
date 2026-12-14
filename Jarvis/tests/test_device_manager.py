import unittest
from unittest.mock import patch

from modules import device_manager


class DeviceManagerTests(unittest.TestCase):
    @patch.object(device_manager, "_run_powershell", return_value="Headphones\nKeyboard")
    def test_bluetooth_reports_detected_devices(self, _powershell):
        response = device_manager.bluetooth_status()
        self.assertIn("Headphones", response)
        self.assertIn("Keyboard", response)

    @patch.object(device_manager, "usb_status", return_value="Active USB devices: Phone.")
    def test_usb_request_is_routed_locally(self, _usb_status):
        self.assertEqual(
            device_manager.handle_device_command("what USB devices are connected"),
            "Active USB devices: Phone.",
        )

    def test_non_device_request_is_not_intercepted(self):
        self.assertIsNone(device_manager.handle_device_command("tell me a joke"))
