from __future__ import annotations

from pathlib import Path

from transfer.encoder import Encoder
from transfer.protocol import TransferProtocol
from transfer.chunker import Chunker
from transfer.integrity import Integrity


class Sender:
    def __init__(self):
        self.encoder = Encoder()
        self.protocol = TransferProtocol()
        self.chunker = Chunker()
        self.integrity = Integrity()

    def send(self, payload: bytes):
        encoded = self.encoder.encode(payload)
        chunks = self.chunker.chunk(encoded.encode("utf-8"), size=512)
        checksum = self.integrity.checksum(payload)
        return {
            "header": self.protocol.header(),
            "sha256": checksum,
            "chunks": len(chunks),
            "payload": encoded,
        }

    def send_file(self, source_path: str, destination_path: str | None = None):
        src = Path(source_path)
        if not src.exists():
            return f"I could not find {source_path}."
        payload = src.read_bytes()
        packet = self.send(payload)
        dest = Path(destination_path) if destination_path else src.with_name(f"{src.stem}_sent_copy{src.suffix}")
        dest.write_bytes(packet["payload"].encode("utf-8"))
        return f"Prepared transfer packet for {src.name}. Saved to {dest}."

    def send_file_from_command(self, command: str):
        parts = command.replace("send file ", "", 1).strip().split()
        if len(parts) < 2:
            return "Use: send file <source path> <destination path>"
        source, destination = parts[0], parts[1]
        return self.send_file(source, destination)
