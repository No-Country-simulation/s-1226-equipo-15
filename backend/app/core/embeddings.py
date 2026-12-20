from __future__ import annotations

from dataclasses import dataclass

EMBEDDING_DIM = 1536


@dataclass(frozen=True)
class FakeEmbedder:
    """Embedder determinista para tests y desarrollo sin proveedor (D5)."""

    dim: int = EMBEDDING_DIM

    async def embed(self, text: str) -> list[float]:
        seed = sum(ord(char) for char in text)
        return [float((seed + index) % 97) / 97 for index in range(self.dim)]
