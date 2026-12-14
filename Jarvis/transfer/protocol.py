from __future__ import annotations


class TransferProtocol:
    def __init__(self):
        self.version = "1.0"

    def header(self):
        return {"version": self.version, "type": "jarvis-transfer"}
