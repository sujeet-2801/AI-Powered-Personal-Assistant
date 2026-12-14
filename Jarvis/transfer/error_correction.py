from __future__ import annotations


class ErrorCorrection:
    def verify(self, payload: bytes):
        return payload is not None and len(payload) > 0
