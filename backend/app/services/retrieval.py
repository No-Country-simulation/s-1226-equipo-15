from __future__ import annotations

from typing import Protocol, runtime_checkable
from uuid import UUID

from app.core.embeddings import EMBEDDING_DIM
from app.schemas.retrieval import RetrievedChunk


@runtime_checkable
class Embedder(Protocol):
    async def embed(self, text: str) -> list[float]: ...


@runtime_checkable
class ChunkSearch(Protocol):
    async def search(
        self, embedding: list[float], topic_id: UUID | None = None, k: int = 5
    ) -> list[RetrievedChunk]: ...


class RetrievalService:
    """Consulta de recuperación top-k por tema o global.

    El proveedor de embeddings se inyecta: D5 sigue abierta y cambiar de
    modelo no debe cambiar esta consulta.
    """

    def __init__(self, chunks: ChunkSearch, embedder: Embedder) -> None:
        self._chunks = chunks
        self._embedder = embedder

    async def retrieve(
        self, query: str, topic_id: UUID | None = None, k: int = 5
    ) -> list[RetrievedChunk]:
        embedding = await self._embedder.embed(query)
        if len(embedding) != EMBEDDING_DIM:
            raise ValueError(
                f"El embedder devolvió {len(embedding)} dimensiones; se esperan {EMBEDDING_DIM}"
            )
        return await self._chunks.search(embedding, topic_id=topic_id, k=k)
