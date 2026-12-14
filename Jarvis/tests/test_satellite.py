import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules import satellite


class SatelliteTests(unittest.TestCase):
    def test_status_requires_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "satellite.json"
            with patch.object(satellite, "CONFIG_PATH", config_path):
                self.assertIn("not configured", satellite.get_status().lower())

    def test_configure_modem_persists_normalised_address(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "satellite.json"
            with patch.object(satellite, "CONFIG_PATH", config_path), patch.object(
                satellite, "DATA_DIR", Path(directory)
            ):
                response = satellite.configure_modem("192.168.1.1/status")

                self.assertIn("saved", response.lower())
                self.assertEqual(
                    satellite._load_config()["modem_status_url"],
                    "http://192.168.1.1/status",
                )
