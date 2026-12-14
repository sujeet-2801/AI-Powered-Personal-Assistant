from __future__ import annotations

from pathlib import Path

from transfer.decoder import Decoder
from transfer.error_correction import ErrorCorrection
from transfer.integrity import Integrity


class Receiver:
    def __init__(self):
        self.decoder = Decoder()
        self.error_correction = ErrorCorrection()
        self.integrity = Integrity()

    def verify(self, payload: bytes, expected_hash: str) -> bool:
        return self.integrity.verify(payload, expected_hash)

    def receive(self, payload: str | bytes):
        if isinstance(payload, bytes):
            payload = payload.decode("utf-8", errors="ignore")
        return self.decoder.decode(payload)

    def receive_file(self, source_path: str, destination_path: str | None = None):
        src = Path(source_path)
        if not src.exists():
            return f"I could not find {source_path}."
        content = src.read_text(encoding="utf-8", errors="ignore")
        decoded = self.receive(content)
        if not self.error_correction.verify(decoded):
            return "Transfer integrity check failed."
        dest = Path(destination_path) if destination_path else src.with_name(f"{src.stem}_received{src.suffix}")
        dest.write_bytes(decoded)
        return f"Received and saved the transferred file to {dest}."

    def receive_file_from_command(self, command: str):
        parts = command.replace("receive file ", "", 1).strip().split()
        if len(parts) < 2:
            return "Use: receive file <source path> <destination path>"
        source, destination = parts[0], parts[1]
        return self.receive_file(source, destination)
