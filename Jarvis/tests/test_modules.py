import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import main
from modules.commands import execute
from modules.system import (
    take_screenshot,
    capture_camera_image,
    adjust_brightness,
    adjust_volume,
)
from modules import android
from modules.weather import get_weather


def test_main_imports_and_basic_commands():
    assert callable(main.ask_gemini)
    assert execute("exit jarvis") == "EXIT"
    assert "Weather" in get_weather("Delhi")
    assert callable(take_screenshot)
    assert callable(capture_camera_image)
    assert callable(adjust_brightness)
    assert callable(adjust_volume)
    assert callable(android.is_adb_available)
    assert callable(android.list_devices)
    assert callable(android.open_app)
    assert callable(android.take_screenshot)
    assert isinstance(execute("android devices"), str)


test_main_imports_and_basic_commands()
print("module smoke test passed")
