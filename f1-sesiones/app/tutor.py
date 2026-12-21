"""Contrato entre el servicio de conversación y el agente tutor."""
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Usage:
    input_tokens: int
    output_tokens: int


class Tutor(Protocol):
    def stream(self, course_id: str, history: list[dict]) -> AsyncIterator[str | Usage]:
        """Emite fragmentos de texto y, al final, un Usage."""
        ...


class PlaceholderTutor:
    """Provisional: sustituir por el agente RAG. No llama a ningún modelo (0 tokens)."""

    async def stream(self, course_id, history):
        yield "Tutor de prueba. "
        yield f"Recibí: {history[-1]['content']}"
        yield Usage(0, 0)
