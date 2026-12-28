from __future__ import annotations

import json
from typing import Any
from uuid import UUID, uuid4

import pytest

from app.core.llm import LLMBackendError
from app.schemas.retrieval import RetrievedChunk
from app.services.quiz_generator import (
    GENERATOR_PROMPT_VERSION,
    QuizGeneratorService,
    difficulty_for_level,
    load_generator_prompt,
)

TOPIC = UUID("11111111-1111-1111-1111-111111111111")
OTHER = UUID("22222222-2222-2222-2222-222222222222")
RUBRIC = [
    {"nombre": "exactitud", "peso": 0.7, "descripcion": "Identifica el concepto"},
    {"nombre": "claridad", "peso": 0.3, "descripcion": "Enunciado claro"},
]


def _fragment(topic: UUID = TOPIC, source: str = "material.md") -> RetrievedChunk:
    return RetrievedChunk(
        id=uuid4(),
        topic_id=topic,
        text="WHERE filtra filas antes de devolver el resultado de SELECT.",
        source_ref=source,
        distance=0.1,
    )


def _question(
    prompt: str,
    *,
    difficulty: str = "media",
    source: str = "material.md",
    qtype: str = "multiple_choice",
) -> dict[str, Any]:
    return {
        "type": qtype,
        "prompt": prompt,
        "options": [{"texto": "WHERE"}, {"texto": "ORDER BY"}]
        if qtype == "multiple_choice"
        else [],
        "difficulty": difficulty,
        "rubric": RUBRIC,
        "source_ref": source,
    }


def _payload(*questions: dict[str, Any]) -> str:
    return json.dumps({"questions": list(questions)}, ensure_ascii=False)


class StubGenerator:
    def __init__(self, responses: list[Any]) -> None:
        self.responses = list(responses)
        self.calls: list[Any] = []

    async def generate(self, messages: Any, *, response_format: Any = None) -> str:
        self.calls.append((messages, response_format))
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


@pytest.mark.asyncio
async def test_generate_returns_valid_questions() -> None:
    stub = StubGenerator(
        [
            _payload(
                _question("¿Qué filtra filas?"),
                _question("Explique WHERE", qtype="short_answer"),
            )
        ]
    )
    result = await QuizGeneratorService(stub).generate(
        topic_id=TOPIC, level=0.5, fragments=[_fragment()], count=2
    )
    assert len(result) == 2
    assert result[0].type == "multiple_choice"
    assert result[1].type == "short_answer"
    assert all(q.source_ref == "material.md" for q in result)
    assert stub.calls[0][1] == {"type": "json_object"}


@pytest.mark.asyncio
async def test_retries_on_invalid_json() -> None:
    stub = StubGenerator(["no es json", _payload(_question("P1"))])
    result = await QuizGeneratorService(stub).generate(
        topic_id=TOPIC, level=0.5, fragments=[_fragment()], count=1
    )
    assert len(result) == 1
    assert len(stub.calls) == 2


@pytest.mark.asyncio
async def test_filters_excluded_duplicates_unknown_sources_and_difficulty() -> None:
    payload = _payload(
        _question("Ya respondida"),
        _question("Nueva 1"),
        _question("Nueva 1"),
        _question("Fuente inventada", source="otro.md"),
        _question("Muy dificil", difficulty="dificil"),
        _question("Sin opciones", qtype="multiple_choice"),
    )
    bad_choices = json.loads(payload)
    bad_choices["questions"][5]["options"] = []
    stub = StubGenerator([json.dumps(bad_choices, ensure_ascii=False)])
    result = await QuizGeneratorService(stub).generate(
        topic_id=TOPIC,
        level=0.2,
        fragments=[_fragment()],
        excluded_prompts=["Ya respondida"],
        count=5,
    )
    assert [q.prompt for q in result] == ["Nueva 1"]


@pytest.mark.asyncio
@pytest.mark.parametrize("responses", [["no json", "tampoco"], [LLMBackendError()]])
async def test_safe_default_when_generation_fails(responses: list[Any]) -> None:
    stub = StubGenerator(responses)
    result = await QuizGeneratorService(stub).generate(
        topic_id=TOPIC, level=0.5, fragments=[_fragment()]
    )
    assert result == []


@pytest.mark.parametrize(
    ("level", "expected"),
    [
        (0.0, "facil"),
        (0.39, "facil"),
        (0.4, "media"),
        (0.74, "media"),
        (0.75, "dificil"),
        (1.0, "dificil"),
    ],
)
def test_difficulty_for_level(level: float, expected: str) -> None:
    assert difficulty_for_level(level) == expected


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "kwargs",
    [
        {"level": 1.5, "fragments": [_fragment()]},
        {"level": 0.5, "fragments": []},
        {"level": 0.5, "fragments": [_fragment(OTHER)]},
        {"level": 0.5, "fragments": [_fragment()], "count": 11},
    ],
)
async def test_invalid_inputs(kwargs: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        await QuizGeneratorService(StubGenerator([])).generate(topic_id=TOPIC, **kwargs)


def test_prompt_is_versioned() -> None:
    assert GENERATOR_PROMPT_VERSION == "generador_v1"
    assert "Fidelidad" in load_generator_prompt()
