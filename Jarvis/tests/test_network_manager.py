import unittest
from unittest.mock import patch

from modules import network_manager


class NetworkManagerTests(unittest.TestCase):
    @patch.object(network_manager, "_run_netsh", return_value="State : connected")
    def test_wifi_reports_connected_state(self, _run_netsh):
        self.assertEqual(network_manager.wifi_status(), "Wi-Fi is connected.")

    @patch.object(network_manager, "get_satellite_status", return_value="Satellite modem is reachable.")
    @patch.object(network_manager, "mobile_5g_status", return_value="Mobile broadband is connected.")
    @patch.object(network_manager, "wifi_status", return_value="Wi-Fi is connected.")
    def test_network_status_combines_all_paths(self, *_mocks):
        status = network_manager.network_status()
        self.assertIn("Wi-Fi is connected.", status)
        self.assertIn("Mobile broadband is connected.", status)
        self.assertIn("Satellite modem is reachable.", status)

    @patch.object(network_manager, "wifi_status", return_value="Wi-Fi is connected.")
    def test_wifi_request_is_intercepted_locally(self, _wifi_status):
        self.assertEqual(
            network_manager.handle_network_command("what is my Wi-Fi status"),
            "Wi-Fi is connected.",
        )

    def test_non_network_request_is_not_intercepted(self):
        self.assertIsNone(network_manager.handle_network_command("tell me a joke"))

    @patch.object(network_manager, "mobile_5g_status", return_value="Mobile data is connected.")
    def test_lte_and_mobile_data_are_routed_locally(self, _mobile_status):
        self.assertEqual(
            network_manager.handle_network_command("is my LTE mobile data working"),
            "Mobile data is connected.",
        )
