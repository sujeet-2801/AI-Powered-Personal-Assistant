import glob
import os
import json
import shutil
import subprocess
import ctypes
from datetime import datetime
from pathlib import Path

try:
    import pyautogui
except ImportError:
    pyautogui = None

try:
    import cv2
except ImportError:
    cv2 = None

try:
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
except Exception:
    AudioUtilities = None


_DATA_DIR = Path(__file__).parent.parent / "data"
_REGISTRY = _DATA_DIR / "process_registry.json"

_APP_ALIASES = {
    "whatsapp": "whatsapp:",
    "microsoft whatsapp": "whatsapp:",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "vscode": "Code.exe",
    "visual studio code": "Code.exe",
    "code": "Code.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "camera": "microsoft.windows.camera:",
    "spotify": "Spotify.exe",
    "teams": "Teams.exe",
    "microsoft teams": "Teams.exe",
}


def _find_executable(executable_name: str):
    executable_name = (executable_name or "").strip()
    if not executable_name:
        return None

    # If it already exists as a path, use it.
    if os.path.isfile(executable_name):
        return executable_name

    # Search in PATH
    path_location = shutil.which(executable_name)
    if path_location:
        return path_location

    # Try common executable variants
    lower = executable_name.lower()
    if not lower.endswith('.exe'):
        candidate = f"{executable_name}.exe"
        path_location = shutil.which(candidate)
        if path_location:
            return path_location

    # Search common Windows program directories for executables.
    search_dirs = [
        os.environ.get("PROGRAMFILES", ""),
        os.environ.get("PROGRAMFILES(X86)", ""),
    ]
    for base in search_dirs:
        if not base:
            continue
        root = Path(base)
        if not root.is_dir():
            continue
        for match in root.rglob("*.exe"):
            try:
                if match.name.lower() == executable_name.lower() or match.name.lower() == f"{executable_name.lower()}.exe":
                    return str(match)
            except Exception:
                continue

    return None


def _ensure_data_dir():
    try:
        _DATA_DIR.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass


def _load_registry():
    _ensure_data_dir()
    if not _REGISTRY.exists():
        return {}
    try:
        with open(_REGISTRY, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_registry(d):
    _ensure_data_dir()
    try:
        with open(_REGISTRY, "w", encoding="utf-8") as f:
            json.dump(d, f)
    except Exception:
        pass


def _run_powershell(command: str):
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except Exception:
        return None


def _get_current_brightness():
    output = _run_powershell(
        "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness"
    )
    if not output:
        return None
    try:
        return int(output.strip().splitlines()[-1])
    except Exception:
        return None


def _set_brightness(value: int):
    if value < 0 or value > 100:
        return False
    command = (
        "$m = Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods; "
        f"$m.WmiSetBrightness(1,{value})"
    )
    result = _run_powershell(command)
    return result is not None


def adjust_brightness(change: int):
    current = _get_current_brightness()
    if current is None:
        return "Brightness control is unavailable on this system."

    new_value = max(0, min(100, current + change))
    if new_value == current:
        return f"Brightness is already at {current}%."

    if _set_brightness(new_value):
        return f"Brightness set to {new_value}%"
    return "Unable to change brightness. Your system may not support programmatic brightness control."


def _get_wave_volume():
    try:
        winmm = ctypes.WinDLL("winmm")
        get_volume = winmm.waveOutGetVolume
        get_volume.argtypes = [ctypes.c_uint, ctypes.POINTER(ctypes.c_uint)]
        get_volume.restype = ctypes.c_uint
        vol = ctypes.c_uint()
        if get_volume(0, ctypes.byref(vol)) != 0:
            return None
        current = vol.value & 0xFFFF
        return current / 0xFFFF * 100
    except Exception:
        return None


def _set_wave_volume(percent: float):
    try:
        winmm = ctypes.WinDLL("winmm")
        set_volume = winmm.waveOutSetVolume
        set_volume.argtypes = [ctypes.c_uint, ctypes.c_uint]
        set_volume.restype = ctypes.c_uint
        value = int(round(percent / 100.0 * 0xFFFF))
        combined = ctypes.c_uint(value | (value << 16))
        return set_volume(0, combined.value) == 0
    except Exception:
        return False


def _set_com_volume(percent: float):
    if AudioUtilities is None:
        return False
    try:
        speakers = AudioUtilities.GetSpeakers()
        interface = speakers.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
        volume.SetMasterVolumeLevelScalar(percent / 100.0, None)
        return True
    except Exception:
        return False


def _get_com_volume():
    if AudioUtilities is None:
        return None
    try:
        speakers = AudioUtilities.GetSpeakers()
        interface = speakers.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
        return float(volume.GetMasterVolumeLevelScalar()) * 100.0
    except Exception:
        return None


def adjust_volume(change: int):
    current = _get_com_volume() if AudioUtilities is not None else None
    if current is None:
        current = _get_wave_volume()
    if current is None:
        return "Volume control is unavailable on this system."

    new_value = max(0, min(100, current + change))
    if new_value == current:
        return f"Volume is already at {int(new_value)}%."

    if (AudioUtilities is not None and _set_com_volume(new_value)) or _set_wave_volume(new_value):
        return f"Volume set to {int(new_value)}%."
    return "Unable to change volume automatically."


def take_screenshot(output_path: str | None = None):
    if pyautogui is None:
        return "Screenshot support is unavailable because pyautogui is not installed."

    destination = Path(output_path) if output_path else _DATA_DIR / "screenshots"
    destination.mkdir(parents=True, exist_ok=True)
    if destination.is_dir():
        filename = f"screenshot_{datetime.now():%Y%m%d_%H%M%S}.png"
        destination = destination / filename

    try:
        pyautogui.screenshot(str(destination))
        return f"Screenshot saved to {destination}" if isinstance(destination, Path) else str(destination)
    except Exception as exc:
        return f"Unable to take screenshot: {exc}"


def capture_camera_image(output_path: str | None = None):
    destination = Path(output_path) if output_path else _DATA_DIR / "camera"
    destination.mkdir(parents=True, exist_ok=True)
    filename = f"camera_{datetime.now():%Y%m%d_%H%M%S}.png"
    file_path = destination / filename

    if cv2 is None:
        try:
            subprocess.Popen(["cmd", "/c", "start", "", "microsoft.windows.camera:"])
            return (
                "Camera app opened. Install OpenCV if you want Jarvis to capture a picture automatically."
            )
        except Exception as exc:
            return f"Unable to open Camera app: {exc}"

    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return "Unable to open the camera."
        ret, frame = cap.read()
        cap.release()
        if not ret or frame is None:
            return "Unable to capture an image from the camera."
        cv2.imwrite(str(file_path), frame)
        return f"Camera image saved to {file_path}"
    except Exception as exc:
        return f"Unable to capture image: {exc}"


def open_app(identifier: str):
    """Open an application by path or common name. Records PID if started by Jarvis."""
    identifier = (identifier or "").strip()
    if not identifier:
        return "No application specified."

    if identifier.isdigit():
        return "Invalid app name. Please provide a real application name or executable path."

    normalized = identifier.lower().strip()
    alias = _APP_ALIASES.get(normalized)
    if alias:
        identifier = alias

    # For UWP-style apps or protocol handlers, invoke via start.
    if identifier.endswith(":"):
        try:
            subprocess.Popen(["cmd", "/c", "start", "", identifier], shell=False)
            return f"Started {normalized}."
        except Exception as exc:
            return f"Failed to open {normalized}: {exc}"

    target = _find_executable(identifier)
    if target:
        try:
            p = subprocess.Popen([target])
            name = Path(target).stem.lower()
            reg = _load_registry()
            reg[name] = reg.get(name, []) + [p.pid]
            _save_registry(reg)
            return f"Started {identifier} (pid {p.pid})."
        except Exception:
            try:
                os.startfile(target)
                return f"Started {identifier}."
            except Exception:
                pass

    # Fallback to Windows start for arbitrary names.
    try:
        subprocess.Popen(["cmd", "/c", "start", "", identifier], shell=False)
        return f"Started {identifier}."
    except Exception as exc:
        return f"Failed to open {identifier}: {exc}"


def close_app(identifier: str):
    """Close an application by name or pid. Uses taskkill on Windows and registry if available."""
    identifier = (identifier or "").strip()
    if not identifier:
        return "No application specified to close."

    # If numeric, treat as PID
    try:
        pid = int(identifier)
        rc = os.system(f"taskkill /PID {pid} /F")
        if rc == 0:
            return f"Terminated process {pid}."
        else:
            return f"Failed to terminate process {pid}."
    except Exception:
        pass

    # Look up registry for PIDs Jarvis started
    name = Path(identifier).stem.lower()
    reg = _load_registry()
    pids = reg.get(name, [])
    success = False
    messages = []

    for pid in list(pids):
        try:
            rc = os.system(f"taskkill /PID {pid} /F")
            if rc == 0:
                success = True
                messages.append(f"Terminated pid {pid}.")
                # remove from registry
                reg[name].remove(pid)
        except Exception:
            pass

    if success:
        _save_registry(reg)
        return " ".join(messages)

    # Try taskkill by image name
    exe_name = identifier if identifier.lower().endswith('.exe') else f"{identifier}.exe"
    try:
        rc = os.system(f"taskkill /IM {exe_name} /F")
        if rc == 0:
            return f"Closed {exe_name}."
    except Exception:
        pass

    # Final fallback
    return f"Could not close {identifier}. Ensure the name is correct or provide a full path/pid."