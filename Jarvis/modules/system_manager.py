"""Non-destructive system-information and desktop-control commands."""
import platform, subprocess

def info(): return f"System: {platform.system()} {platform.release()}, {platform.machine()}."
def open_tool(name):
    targets = {"task manager": "taskmgr", "control panel": "control", "settings": "ms-settings:"}
    try:
        subprocess.Popen(["cmd", "/c", "start", "", targets[name]])
        return f"Opening {name}."
    except Exception as exc: return f"Unable to open {name}: {exc}"
def handle(command):
    if "system information" in command: return info()
    for name in ("task manager", "control panel", "settings"):
        if f"open {name}" in command: return open_tool(name)
    return None
