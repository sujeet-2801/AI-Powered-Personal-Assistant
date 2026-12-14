from __future__ import annotations

import os
import subprocess
from datetime import datetime


class SystemCommands:
    # Extended app mappings with common applications
    APPS_MAPPING = {
        # Browsers
        "chrome": "chrome.exe",
        "google chrome": "chrome.exe",
        "edge": "msedge.exe",
        "microsoft edge": "msedge.exe",
        "firefox": "firefox.exe",
        
        # Communication
        "whatsapp": "C:\\Program Files\\WindowsApps\\5A894381B510_*\\WhatsApp.exe",
        "discord": "discord.exe",
        "telegram": "telegram.exe",
        "slack": "slack.exe",
        
        # Office
        "word": "winword.exe",
        "excel": "excel.exe",
        "powerpoint": "powerpnt.exe",
        "outlook": "outlook.exe",
        
        # Utilities
        "notepad": "notepad",
        "calculator": "calc",
        "cmd": "cmd",
        "command prompt": "cmd",
        "powershell": "powershell",
        "file explorer": "explorer",
        "settings": "ms-settings:",
        "task manager": "taskmgr.exe",
        
        # Development
        "visual studio code": "code",
        "vscode": "code",
        "vs code": "code",
        "git": "git.exe",
        
        # Media
        "vlc": "vlc.exe",
        "spotify": "spotify.exe",
        "youtube": "msedge.exe https://www.youtube.com",
        
        # Other
        "paint": "mspaint.exe",
        "steam": "steam.exe",
    }
    
    def open_application(self, command: str) -> str:
        target = command[5:].strip().lower()
        
        # Look up the application
        app_path = self.APPS_MAPPING.get(target)
        
        if not app_path:
            # Provide helpful suggestions
            similar_apps = self._find_similar_app(target)
            if similar_apps:
                return f"Did you mean {similar_apps}? I can open those."
            return f"I don't recognize '{target}'. Try asking me to open: chrome, firefox, notepad, discord, whatsapp, excel, word, or task manager."
        
        try:
            if os.name == "nt":
                # Handle special cases and wildcards
                if "*" in app_path:
                    # For wildcards (like WhatsApp), expand the path
                    expanded_path = self._expand_app_path(app_path)
                    if expanded_path:
                        os.startfile(expanded_path)
                    else:
                        return f"'{target}' is installed but could not be launched. Make sure it's in the standard location."
                else:
                    os.startfile(app_path)
            else:
                subprocess.Popen([app_path])
            
            return f"Opening {target}."
        except (OSError, FileNotFoundError):
            return f"'{target}' is not installed or could not be opened. Please install it first."
        except Exception as exc:
            return f"Failed to open '{target}': {str(exc)[:50]}"
    
    def _expand_app_path(self, pattern: str) -> str | None:
        """Expand wildcard paths (e.g., for WhatsApp)."""
        import glob
        matches = glob.glob(pattern)
        return matches[0] if matches else None
    
    def _find_similar_app(self, target: str) -> str | None:
        """Find similar app names for suggestions."""
        close_matches = [app for app in self.APPS_MAPPING.keys() 
                        if len(set(app) & set(target)) > 0][:3]
        if close_matches:
            return " or ".join(close_matches)
        return None

    def run_command(self, command: str) -> str:
        raw = command.replace("run ", "", 1).strip()
        if not raw:
            return "What command should I run?"
        try:
            completed = subprocess.run(raw, shell=True, capture_output=True, text=True, timeout=20)
            output = (completed.stdout or completed.stderr or "Command completed.").strip()
            return output[:1000] if output else "Command completed successfully."
        except Exception as exc:
            return f"Command failed: {exc}"

    def get_time_or_date(self, command: str) -> str:
        text = command.lower()
        if "date" in text:
            return f"Today is {datetime.now().strftime('%A, %d %B %Y')}."
        return f"The current time is {datetime.now().strftime('%I:%M %p')} ."
