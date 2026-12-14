"""Local status checks for Bluetooth, USB, and Android phone connections."""

from __future__ import annotations

import subprocess

from modules import android


def _run_powershell(command: str) -> str:
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        return (result.stdout or result.stderr).strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return ""


def bluetooth_status() -> str:
    """List active Bluetooth devices reported by Windows Plug and Play."""
    output = _run_powershell(
        "Get-PnpDevice -PresentOnly -Class Bluetooth | "
        "Where-Object {$_.Status -eq 'OK'} | "
        "Select-Object -ExpandProperty FriendlyName"
    )
    if "access denied" in output.lower():
        return "Bluetooth device status needs Windows administrator permission to be checked."
    devices = [line.strip() for line in output.splitlines() if line.strip()]
    if not devices:
        return "No active Bluetooth or paired Bluetooth devices were detected."

    names = ", ".join(devices[:5])
    remaining = len(devices) - 5
    suffix = f", and {remaining} more" if remaining else ""
    return f"Bluetooth is active. Detected paired or active devices: {names}{suffix}."


def usb_status() -> str:
    output = _run_powershell(
        "Get-PnpDevice -PresentOnly | "
        "Where-Object {$_.InstanceId -like 'USB*' -and $_.Status -eq 'OK'} | "
        "Select-Object -ExpandProperty FriendlyName"
    )
    if "access denied" in output.lower():
        return "USB device status needs Windows administrator permission to be checked."
    devices = [line.strip() for line in output.splitlines() if line.strip()]
    if not devices:
        return "No active USB devices were detected."

    names = ", ".join(devices[:5])
    remaining = len(devices) - 5
    suffix = f", and {remaining} more" if remaining else ""
    return f"Active USB devices: {names}{suffix}."


def phone_connection_status() -> str:
    devices = android.list_devices()
    if devices:
        return f"Phone connection is active through USB debugging. Connected device IDs: {', '.join(devices)}."
    if not android.is_adb_available():
        return "Phone connection could not be checked because Android platform tools are unavailable."
    return "No Android phone is connected with USB debugging enabled."


def handle_device_command(command: str) -> str | None:
    command = command.lower().strip()
    if "bluetooth" in command or "paired device" in command:
        return bluetooth_status()
    if (
        "phone connection" in command
        or "connected phone" in command
        or "android connection" in command
        or "android device" in command
        or "android devices" in command
    ):
        return phone_connection_status()
    if "usb" in command:
        return usb_status()
    return None
