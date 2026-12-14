"""Safe screenshot capture and clipboard support."""
from datetime import datetime
from pathlib import Path

try:
    import pyautogui
except ImportError:
    pyautogui = None

SCREENSHOTS = Path(__file__).resolve().parent.parent / "data" / "screenshots"

def capture(region=None):
    if pyautogui is None:
        return "Screenshot support is unavailable because pyautogui is not installed."
    try:
        SCREENSHOTS.mkdir(parents=True, exist_ok=True)
        path = SCREENSHOTS / f"screenshot_{datetime.now():%Y%m%d_%H%M%S}.png"
        image = pyautogui.screenshot(region=region)
        image.save(path)
        return "Screenshot captured successfully."
    except Exception as exc:
        return f"Unable to capture screenshot: {exc}"

def handle(command):
    if any(phrase in command for phrase in ("take a screenshot", "take screenshot", "capture screen", "screenshot this", "save screenshot")):
        return capture()
    return None
