"""
Interactive transfer helper for Jarvis.
Provides a console flow to: select a file, choose recipient, and choose transfer method.
This is intentionally conservative: it shows instructions for WhatsApp and will only run automation
if you explicitly opt into it and the helper script exists.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[2]


def list_files(directory: Path, limit: int = 20):
    files = [p for p in directory.iterdir() if p.is_file()]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return files[:limit]


def prompt_file_selection() -> Optional[Path]:
    cwd = Path.cwd()
    print("Select File to send (choose number or enter full path):\n")
    recent = list_files(cwd)
    for i, p in enumerate(recent, start=1):
        print(f"{i}. {p.name} ({p.stat().st_size} bytes)")
    print("0. Enter a custom path")
    choice = input("Choice: ").strip()
    if choice == "0":
        path = input("Enter full file path: ").strip()
        p = Path(path)
        if p.exists() and p.is_file():
            return p
        print("File not found.")
        return None
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(recent):
            return recent[idx]
    except Exception:
        pass
    print("Invalid selection.")
    return None


def prompt_recipient() -> str:
    r = input("Who is receiving the file? (name or contact): ").strip()
    return r


def prompt_method() -> str:
    methods = ["WhatsApp", "Screen/Camera", "Other"]
    print("Choose Transfer Method:")
    for i, m in enumerate(methods, start=1):
        print(f"{i}. {m}")
    choice = input("Method: ").strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(methods):
            return methods[idx]
    except Exception:
        pass
    # allow direct names
    if choice.lower() in (m.lower() for m in methods):
        return choice
    print("Invalid method, defaulting to Other")
    return "Other"


def handle_whatsapp(file_path: Path, recipient: str):
    print(f"\nWhatsApp selected. Preparing to send '{file_path.name}' to {recipient}.")
    helper = ROOT / "utils" / "whatsapp_send.py"
    if helper.exists():
        confirm = input("A WhatsApp helper script exists. Run it now? (y/N): ").strip().lower()
        if confirm == "y":
            # run the helper script with args
            cmd = f'python "{helper}" "{file_path}" "{recipient}"'
            print("Executing:", cmd)
            os.system(cmd)
            return
    print("No automation run. Instructions:")
    print(" - Open WhatsApp Web or Desktop and scan QR (if needed).")
    print(f" - Open chat with {recipient} and attach the file located at: {file_path}")
    print(" - Send the file.")


def handle_screen_camera(file_path: Path, recipient: str):
    print("\nScreen/Camera transfer selected.")
    cam_module = ROOT / "camera" / "camera_capture.py"
    if cam_module.exists():
        print("If you want to capture an image or transfer via nearby device, use the camera module.")
        use_cam = input("Open camera module now? (y/N): ").strip().lower()
        if use_cam == "y":
            # Try to import and call a `capture_image` function if present.
            try:
                sys.path.insert(0, str(ROOT))
                from camera.camera_capture import capture_image  # type: ignore
                out = capture_image()
                print("Captured to:", out)
            except Exception as e:
                print("Could not run camera module:", e)
                print("Please run the camera module manually.")
            finally:
                if str(ROOT) in sys.path:
                    sys.path.remove(str(ROOT))
            return
    print("No camera automation available. Consider using Nearby Share, Bluetooth, or AirDrop depending on your devices.")


def handle_other(file_path: Path, recipient: str):
    print("\nOther methods selected.")
    print("Options:")
    print(" - Upload to Google Drive / OneDrive and share link")
    print(" - Use email attachment")
    print(" - Use your phone to transfer via USB")
    choice = input("Would you like a Google Drive upload helper (not implemented)? (y/N): ").strip().lower()
    if choice == "y":
        print("I can add an uploader script if you want. Ask me to implement 'drive upload' and I'll scaffold it.")


def interactive_transfer():
    file_path = None
    while not file_path:
        file_path = prompt_file_selection()
        if not file_path:
            retry = input("Try again? (y/N): ").strip().lower()
            if retry != "y":
                print("Aborting transfer.")
                return
    recipient = prompt_recipient()
    method = prompt_method()
    if method.lower().startswith("whatsapp"):
        handle_whatsapp(file_path, recipient)
    elif method.lower().startswith("screen") or "camera" in method.lower():
        handle_screen_camera(file_path, recipient)
    else:
        handle_other(file_path, recipient)


if __name__ == "__main__":
    interactive_transfer()
