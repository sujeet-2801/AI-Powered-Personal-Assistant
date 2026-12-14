"""Satellite modem connectivity helpers for Jarvis.

The module works with any modem that exposes a small HTTP status endpoint.
It deliberately does not claim to control antenna hardware: it reports the
configured link state and tests whether the modem endpoint is reachable.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CONFIG_PATH = DATA_DIR / "satellite_config.json"
DEFAULT_CONFIG = {
    "modem_status_url": "",
    "service_url": "",
    "antenna_name": "Satellite antenna",
}


def _load_config() -> dict:
    try:
        with CONFIG_PATH.open("r", encoding="utf-8") as config_file:
            saved_config = json.load(config_file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        saved_config = {}

    return {**DEFAULT_CONFIG, **saved_config}


def _save_config(config: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    with CONFIG_PATH.open("w", encoding="utf-8") as config_file:
        json.dump(config, config_file, indent=2)


def _normalise_url(url: str) -> str:
    url = url.strip()
    if url and not url.startswith(("http://", "https://")):
        return f"http://{url}"
    return url


def configure_modem(status_url: str) -> str:
    """Store the modem's HTTP status endpoint."""
    status_url = _normalise_url(status_url)
    if not status_url:
        return "Please provide the satellite modem address."

    config = _load_config()
    config["modem_status_url"] = status_url
    _save_config(config)
    return "Satellite modem endpoint saved. Say satellite status to test the link."


def configure_service(service_url: str) -> str:
    """Store the provider's custom satellite-service URL."""
    service_url = _normalise_url(service_url)
    if not service_url:
        return "Please provide the satellite service address."

    config = _load_config()
    config["service_url"] = service_url
    _save_config(config)
    return "Custom satellite service saved."


def get_status() -> str:
    """Check access to the configured modem status endpoint."""
    config = _load_config()
    modem_url = config["modem_status_url"]
    antenna = config["antenna_name"]

    if not modem_url:
        return (
            "Satellite modem is not configured. Say configure satellite modem "
            "followed by its address."
        )

    try:
        with urlopen(modem_url, timeout=4) as response:
            status_code = response.status
    except (URLError, OSError, ValueError):
        return (
            f"I could not reach the satellite modem at {modem_url}. "
            f"Please check the modem and {antenna}."
        )

    return (
        f"Satellite modem is reachable through {antenna}. "
        f"The satellite network endpoint responded with status {status_code}."
    )


def get_service_url() -> str:
    return _load_config()["service_url"]


def help_text() -> str:
    return (
        "Say satellite status to test the modem, configure satellite modem "
        "followed by its address, configure satellite service followed by a URL, "
        "or open satellite service."
    )
