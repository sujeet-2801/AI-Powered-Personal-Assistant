from __future__ import annotations

import base64


class Decoder:
    def decode(self, data: str) -> bytes:
        return base64.b64decode(data)
