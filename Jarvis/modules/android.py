import os
import re
import subprocess
from pathlib import Path


from pathlib import Path


WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
LOCAL_ADB = WORKSPACE_ROOT / "tools" / "platform-tools" / "platform-tools" / "adb.exe"
ADB_PATH = str(LOCAL_ADB) if LOCAL_ADB.exists() else "adb"


def _run_command(args, capture_output=True):
    try:
        return subprocess.run(
            args,
            capture_output=capture_output,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return None


def is_adb_available():
    result = _run_command([ADB_PATH, "version"])
    if result is None:
        return False
    return result.returncode == 0


def list_devices():
    result = _run_command([ADB_PATH, "devices"])
    if result is None:
        return []
    devices = []
    for line in result.stdout.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            devices.append(parts[0])
    return devices


def open_app(package_or_activity):
    if not package_or_activity:
        return "No app specified."
    if not is_adb_available():
        return "ADB is not available. Install Android platform tools first."
    result = _run_command([ADB_PATH, "shell", "am", "start", "-a", "android.intent.action.VIEW", package_or_activity])
    if not result:
        return "Unable to run ADB command."
    if result.returncode == 0:
        return f"Started {package_or_activity}."
    return f"Failed to start app: {result.stderr.strip() or result.stdout.strip()}"


def tap(x, y):
    if not is_adb_available():
        return "ADB is not available."
    result = _run_command([ADB_PATH, "shell", "input", "tap", str(x), str(y)])
    if result and result.returncode == 0:
        return f"Tapped at ({x}, {y})."
    return "Tap command failed."


def swipe(x1, y1, x2, y2, duration=500):
    if not is_adb_available():
        return "ADB is not available."
    result = _run_command([ADB_PATH, "shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), str(duration)])
    if result and result.returncode == 0:
        return f"Swiped from ({x1}, {y1}) to ({x2}, {y2})."
    return "Swipe command failed."


def take_screenshot(output_dir="./data/android_screenshots"):
    if not is_adb_available():
        return "ADB is not available."

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    file_name = f"screen_{Path.cwd().name}_{len(list(output_path.glob('*.png')))+1}.png"
    target = output_path / file_name

    result = _run_command([ADB_PATH, "exec-out", "screencap", "-p"], capture_output=False)
    if result is None:
        return "Unable to capture screenshot."

    with open(target, "wb") as handle:
        handle.write(result.stdout.encode("utf-8"))

    return f"Screenshot saved to {target}"


def install_apk(apk_path):
    if not apk_path:
        return "No APK path provided."
    if not is_adb_available():
        return "ADB is not available."
    result = _run_command([ADB_PATH, "install", apk_path])
    if result and result.returncode == 0:
        return f"Installed {apk_path}."
    return f"Install failed: {result.stderr.strip() or result.stdout.strip()}"
