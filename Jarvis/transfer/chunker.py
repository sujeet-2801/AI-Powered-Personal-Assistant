from __future__ import annotations


class Chunker:
    def chunk(self, data: bytes, size: int = 1024):
        return [data[i:i + size] for i in range(0, len(data), size)]
