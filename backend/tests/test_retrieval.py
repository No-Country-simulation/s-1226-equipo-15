from __future__ import annotations

from typing import cast
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.embeddings import EMBEDDING_DIM, FakeEmbedder
from app.repositories.content import ContentChunkRepository
from app.schemas.retrieval import RetrievedChunk
from app.services.retrieval import RetrievalService

TOPIC = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")


class StubChunks:
    def __init__(self, results: list[RetrievedChunk]) -> None:
        self.results = results
        self.calls: list[tuple[list[float], UUID | None, int]] = []

    async def search(
        self, embedding: list[float], topic_id: UUID | None = None, k: int = 5
    ) -> list[RetrievedChunk]:
        self.calls.append((embedding, topic_id, k))
        return self.results


@pytest.mark.asyncio
async def test_retrieve_uses_embedder_and_passes_filters() -> None:
    embedder = FakeEmbedder()
    expected = await embedder.embed("¿qué es una transacción?")
    stub = StubChunks([RetrievedChunk(uuid4(), TOPIC, "texto", "fuente", 0.25)])
    service = RetrievalService(stub, embedder)

    result = await service.retrieve("¿qué es una transacción?", topic_id=TOPIC, k=3)

    assert result[0].distance == pytest.approx(0.25)
    assert stub.calls == [(expected, TOPIC, 3)]


@pytest.mark.asyncio
async def test_retrieve_rejects_wrong_embedding_dimension() -> None:
    class BadEmbedder:
        async def embed(self, text: str) -> list[float]:
            return [1.0, 0.0]

    service = RetrievalService(StubChunks([]), BadEmbedder())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match=str(EMBEDDING_DIM)):
        await service.retrieve("cualquier cosa")


def test_fake_embedder_is_deterministic_and_sized() -> None:
    embedder = FakeEmbedder()
    assert embedder.embed.__code__.co_argcount == 2  # self + text

    import asyncio

    first = asyncio.run(embedder.embed("SELECT * FROM usuarios"))
    second = asyncio.run(embedder.embed("SELECT * FROM usuarios"))
    assert first == second
    assert len(first) == EMBEDDING_DIM


def test_repository_validates_k_before_touching_db() -> None:
    repo = ContentChunkRepository(cast(AsyncSession, object()))
    with pytest.raises(ValueError):
        import asyncio

        asyncio.run(repo.search([0.0] * EMBEDDING_DIM, k=0))
