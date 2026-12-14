"""User preferences and configuration management for Jarvis."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

CONFIG_DIR = Path(__file__).parent.parent / "data"
CONFIG_FILE = CONFIG_DIR / "jarvis_config.json"


def load_config() -> dict[str, Any]:
    """Load user configuration from file."""
    if not CONFIG_FILE.exists():
        return _get_default_config()
    
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return _get_default_config()


def save_config(config: dict[str, Any]) -> bool:
    """Save user configuration to file."""
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception:
        return False


def get_setting(key: str, default: Any = None) -> Any:
    """Get a specific setting."""
    config = load_config()
    return config.get(key, default)


def set_setting(key: str, value: Any) -> bool:
    """Set a specific setting."""
    config = load_config()
    config[key] = value
    return save_config(config)


def _get_default_config() -> dict[str, Any]:
    """Return default configuration."""
    return {
        "user_name": "User",
        "use_voice": True,
        "verbose_mode": False,
        "temperature": 0.7,
        "max_context_messages": 10,
        "language": "en-US",
        "theme": "dark",
        "response_timeout": 30,
        "auto_save_memory": True,
        "enable_logging": True,
    }


class JarvisConfig:
    """Configuration manager for Jarvis."""
    
    def __init__(self):
        """Initialize configuration manager."""
        self.config = load_config()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value."""
        self.config[key] = value
        save_config(self.config)
    
    def update(self, updates: dict[str, Any]) -> None:
        """Update multiple configuration values."""
        self.config.update(updates)
        save_config(self.config)
    
    def reset(self) -> None:
        """Reset to default configuration."""
        self.config = _get_default_config()
        save_config(self.config)
    
    @property
    def user_name(self) -> str:
        """Get user's name."""
        return self.get("user_name", "User")
    
    @user_name.setter
    def user_name(self, value: str) -> None:
        """Set user's name."""
        self.set("user_name", value)
    
    @property
    def use_voice(self) -> bool:
        """Check if voice is enabled."""
        return self.get("use_voice", True)
    
    @use_voice.setter
    def use_voice(self, value: bool) -> None:
        """Set voice preference."""
        self.set("use_voice", value)
    
    @property
    def verbose_mode(self) -> bool:
        """Check if verbose mode is enabled."""
        return self.get("verbose_mode", False)
    
    @verbose_mode.setter
    def verbose_mode(self, value: bool) -> None:
        """Set verbose mode."""
        self.set("verbose_mode", value)
