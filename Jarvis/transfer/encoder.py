from __future__ import annotations

import base64


class Encoder:
    def encode(self, data: bytes) -> str:
        return base64.b64encode(data).decode("utf-8")
