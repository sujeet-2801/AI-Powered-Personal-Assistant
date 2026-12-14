from __future__ import annotations

from pathlib import Path

from modules.screenshot_manager import capture as capture_screenshot


class FileCommands:
    def list_files(self, command: str):
        base_dir = Path.cwd()
        entries = [p.name for p in sorted(base_dir.iterdir())]
        return "Files in the current directory: " + ", ".join(entries) if entries else "The current directory is empty."

    def read_file(self, command: str):
        file_path = command.replace("read file", "", 1).strip()
        if not file_path:
            return "Which file should I read?"
        path = Path(file_path)
        if not path.exists():
            return f"I could not find {file_path}."
        return path.read_text(encoding="utf-8", errors="ignore")[:2000]

    def take_screenshot(self):
        return capture_screenshot()

    def send_file(self, source_path: str, target_path: str | None = None):
        src = Path(source_path)
        if not src.exists():
            return f"I could not find {source_path}."
        payload = src.read_bytes()
        destination = Path(target_path) if target_path else src.with_name(f"{src.stem}_copy{src.suffix}")
        destination.write_bytes(payload)
        return f"Copied file to {destination}."
