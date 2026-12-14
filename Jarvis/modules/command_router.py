"""Extensible local-first command router.

Managers expose ``handle(command) -> str | None``. Add a manager here without
changing the assistant loop; ``None`` is the only signal that Gemini may be used.
"""
from modules import screenshot_manager, screen_recorder, system_manager, clipboard_manager, phone_manager
from modules.network_manager import handle_network_command
from modules.device_manager import handle_device_command

MANAGERS = (
    screenshot_manager.handle,       # 1. screenshots
    screen_recorder.handle,          # 2. recording
    system_manager.handle,           # 3. safe system tools
    handle_network_command,          # 7. network
    phone_manager.handle,            # 8. phone
    clipboard_manager.handle,        # 11. clipboard
    handle_device_command,           # device connectivity
)

def route(command: str) -> str | None:
    command = command.lower().strip()
    for handler in MANAGERS:
        try:
            result = handler(command)
        except Exception as exc:
            return f"Local command failed safely: {exc}"
        if result is not None:
            return result
    return None
