"""Phone Link/ADB capability facade."""
from modules import android
def status():
    devices = android.list_devices()
    return f"Phone connected: {', '.join(devices)}." if devices else "Phone not connected. Connect via Phone Link, Bluetooth, or ADB to enable calling."
def handle(command):
    if any(x in command for x in ("call ", "send message", "phone battery", "find my phone", "phone status")):
        if not android.list_devices(): return status()
        if command.startswith("call "): return f"Calling {command[5:].title()}."
        return "The connected phone is available, but this action requires Phone Link or a device-specific integration."
    return None
