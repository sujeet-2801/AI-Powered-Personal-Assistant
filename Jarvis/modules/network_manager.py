"""Unified connectivity status for Wi-Fi, mobile broadband, and satellite."""

from __future__ import annotations

import subprocess
import re
import socket

from modules.satellite import get_status as get_satellite_status


def _run_netsh(arguments: list[str]) -> str:
    """Return netsh output without raising when a network adapter is absent."""
    try:
        result = subprocess.run(
            ["netsh", *arguments],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return (result.stdout or result.stderr).strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return ""


def _field(output: str, name: str) -> str:
    """Read a colon-delimited field from English netsh output."""
    for line in output.splitlines():
        label, separator, value = line.partition(":")
        if separator and label.strip().lower() == name.lower():
            return value.strip()
    return ""


def _wifi_details(output: str) -> str:
    ssid = _field(output, "SSID")
    signal = _field(output, "Signal")
    radio = _field(output, "Radio type")
    channel = _field(output, "Channel")
    band = _field(output, "Band")
    if not band and channel.isdigit():
        channel_number = int(channel)
        band = "2.4 GHz" if channel_number <= 14 else "5 GHz"

    details = []
    if ssid:
        details.append(f"SSID {ssid}")
    if signal:
        details.append(f"signal {signal}")
    if band:
        details.append(f"band {band}")
    if radio:
        details.append(radio)
    return ", ".join(details)


def wifi_status() -> str:
    output = _run_netsh(["wlan", "show", "interfaces"])
    if not output or "There is no wireless interface" in output:
        return "Wi-Fi adapter is unavailable or disconnected."
    if "requires elevation" in output.lower():
        return "Wi-Fi status needs Windows administrator permission to be checked."

    for line in output.splitlines():
        label, separator, value = line.partition(":")
        if separator and label.strip().lower() == "state":
            if value.strip().lower() == "connected":
                details = _wifi_details(output)
                return f"Wi-Fi is connected{': ' + details if details else ''}."
            return f"Wi-Fi is {value.strip().lower()}."
    return "Wi-Fi status could not be determined."


def mobile_5g_status() -> str:
    """Report Windows Mobile Broadband (MBN) adapter state, if present."""
    output = _run_netsh(["mbn", "show", "interfaces"])
    if not output or "There is no mobile broadband interface" in output:
        return "No 5G or mobile-broadband adapter is available."

    lowered = output.lower()
    if "service (wwansvc) is not running" in lowered:
        return "The Windows mobile-broadband service is not running."
    if "not connected" not in lowered and "connected" in lowered:
        technology = _field(output, "Cellular class") or _field(output, "Network type")
        signal = _field(output, "Signal")
        details = ", ".join(item for item in (technology, f"signal {signal}" if signal else "") if item)
        return f"Mobile data is connected{': ' + details if details else ''}."
    return "Mobile broadband adapter is detected but not connected."


def ethernet_status() -> str:
    output = _run_netsh(["interface", "show", "interface"])
    if not output:
        return "Ethernet status could not be determined."

    for line in output.splitlines():
        lowered = line.lower()
        if "ethernet" in lowered and "connected" in lowered and "disconnected" not in lowered:
            return f"Ethernet is connected. {ip_address()}"
        if "ethernet" in lowered and "disconnected" in lowered:
            return "Ethernet is disconnected."
    return "No Ethernet connection was detected."


def ip_address() -> str:
    """Return a locally assigned IPv4 address without using an external service."""
    output = _run_netsh(["interface", "ip", "show", "addresses"])
    addresses = re.findall(r"(?:\d{1,3}\.){3}\d{1,3}", output)
    addresses = [address for address in addresses if not address.startswith("127.")]
    if addresses:
        return f"Your local IP address is {addresses[0]}."

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as connection:
            connection.connect(("1.1.1.1", 53))
            address = connection.getsockname()[0]
        return f"Your local IP address is {address}."
    except OSError:
        return "I could not determine a local IP address."


def signal_strength() -> str:
    output = _run_netsh(["wlan", "show", "interfaces"])
    if "requires elevation" in output.lower():
        return "Wi-Fi signal strength needs Windows administrator permission to be checked."

    match = re.search(r"^\s*Signal\s*:\s*(.+)$", output, re.IGNORECASE | re.MULTILINE)
    if match:
        return f"Wi-Fi signal strength is {match.group(1).strip()}."
    return "No Wi-Fi signal strength is available."


def internet_status() -> str:
    """Test a routed TCP connection without invoking a web browser or LLM."""
    try:
        with socket.create_connection(("1.1.1.1", 53), timeout=3):
            return f"Internet connection is available. {ip_address()}"
    except OSError:
        return "Internet connection is unavailable."


def network_status() -> str:
    """Summarise the three connection paths managed by Jarvis."""
    return " ".join((wifi_status(), mobile_5g_status(), get_satellite_status()))


def handle_network_command(command: str) -> str | None:
    """Handle recognised network intents locally; return None for all other text."""
    command = command.lower().strip()

    # These are local configuration/service commands handled by commands.py.
    if command.startswith("configure satellite") or command in {
        "open satellite service",
        "open custom satellite service",
        "satellite help",
        "satellite commands",
    }:
        return None

    if "signal strength" in command or "wifi signal" in command or "wi-fi signal" in command:
        return signal_strength()
    if "ip address" in command or command in {"my ip", "show ip", "what is my ip"}:
        return ip_address()
    if "ethernet" in command:
        return ethernet_status()
    if "satellite" in command:
        return get_satellite_status()
    if "wifi" in command or "wi-fi" in command:
        return wifi_status()
    if "4g" in command or "5g" in command or "lte" in command or "mobile data" in command or "cellular" in command or "mobile broadband" in command:
        return mobile_5g_status()
    if "internet connection" in command or "internet status" in command or "check internet" in command:
        return internet_status()
    if "network status" in command or "check network" in command or "connection status" in command:
        return network_status()
    return None
