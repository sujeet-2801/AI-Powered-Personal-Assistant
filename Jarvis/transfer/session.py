from __future__ import annotations

from pathlib import Path

from transfer.receiver import Receiver
from transfer.sender import Sender


class TransferSession:
    def __init__(self):
        self.sender = Sender()
        self.receiver = Receiver()

    def sender_mode(self, source_path: str, destination_path: str | None = None):
        return self.sender.send_file(source_path, destination_path)

    def receiver_mode(self, source_path: str, destination_path: str | None = None):
        return self.receiver.receive_file(source_path, destination_path)

    def verify_round_trip(self, payload: bytes, expected_hash: str):
        return self.receiver.verify(payload, expected_hash)
