from __future__ import annotations

import hashlib


class Integrity:
    def checksum(self, payload: bytes) -> str:
        return hashlib.sha256(payload).hexdigest()

    def verify(self, payload: bytes, expected: str) -> bool:
        return self.checksum(payload) == expected
