from __future__ import annotations

import json
from typing import Any

import pytest
from pydantic import ValidationError

from app.core.llm import LLMBackendError
from app.services.evaluator import (
    EVALUATOR_PROMPT_VERSION,
    EvaluatorService,
    load_evaluator_prompt,
)

CRITERIA = [
    {"nombre": "exactitud", "peso": 0.6, "descripcion": "Concepto correcto"},
    {"nombre": "claridad", "peso": 0.4, "descripcion": "Explicación clara"},
]


def _valid_json(
    *, score: float = 0.8, feedback: str = "Revisa la condición de filtro."
) -> str:
    return json.dumps(
        {
            "score": score,
            "feedback": feedback,
            "justificacion": [
                {
                    "nombre": "exactitud",
                    "puntaje": 0.8,
                    "comentario": "Identificó SELECT",
                },
                {
                    "nombre": "claridad",
                    "puntaje": 0.8,
                    "comentario": "Explicación breve",
                },
            ],
            "error_type": "filtro_omitido",
        }
    )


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
async def test_evaluate_returns_validated_result() -> None:
    stub = StubGenerator([_valid_json()])
    result = await EvaluatorService(stub).evaluate(
        question="¿Qué cláusula filtra filas?", criteria=CRITERIA, answer="WHERE"
    )
    assert result.score == pytest.approx(0.8)
    assert result.error_type == "filtro_omitido"
    assert len(result.justificacion) == 2
    assert stub.calls[0][1] == {"type": "json_object"}


@pytest.mark.asyncio
async def test_retries_after_invalid_json() -> None:
    stub = StubGenerator(["no es json", _valid_json()])
    result = await EvaluatorService(stub).evaluate(
        question="P", criteria=CRITERIA, answer="R"
    )
    assert result.score == pytest.approx(0.8)
    assert len(stub.calls) == 2


@pytest.mark.asyncio
async def test_retries_when_criteria_names_do_not_match() -> None:
    bad = json.dumps(
        {
            "score": 0.9,
            "feedback": "Bien",
            "justificacion": [{"nombre": "otro", "puntaje": 0.9, "comentario": "x"}],
        }
    )
    stub = StubGenerator([bad, _valid_json()])
    result = await EvaluatorService(stub).evaluate(
        question="P", criteria=CRITERIA, answer="R"
    )
    assert result.score == pytest.approx(0.8)
    assert len(stub.calls) == 2


@pytest.mark.asyncio
async def test_retries_when_feedback_leaks_solution() -> None:
    leak = _valid_json(feedback="La respuesta correcta es WHERE id > 100")
    stub = StubGenerator([leak, _valid_json()])
    result = await EvaluatorService(stub).evaluate(
        question="P", criteria=CRITERIA, answer="R"
    )
    assert "respuesta correcta" not in result.feedback.lower()
    assert "NO reveles" in stub.calls[1][0][0]["content"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "responses",
    [
        ["no es json", "tampoco"],
        [LLMBackendError()],
    ],
)
async def test_safe_default_on_failure(responses: list[Any]) -> None:
    stub = StubGenerator(responses)
    result = await EvaluatorService(stub, max_retries=2).evaluate(
        question="P", criteria=CRITERIA, answer="R"
    )
    assert result.score == 0.0
    assert result.error_type == "evaluacion_no_disponible"
    assert {item.nombre for item in result.justificacion} == {"exactitud", "claridad"}


@pytest.mark.asyncio
async def test_consistent_score_over_five_repetitions() -> None:
    stub = StubGenerator([_valid_json() for _ in range(5)])
    scores = [
        (
            await EvaluatorService(stub).evaluate(
                question="P", criteria=CRITERIA, answer="R"
            )
        ).score
        for _ in range(5)
    ]
    assert len(set(scores)) == 1


def test_prompt_is_versioned_and_has_rules() -> None:
    prompt = load_evaluator_prompt()
    assert EVALUATOR_PROMPT_VERSION == "evaluador_v1"
    assert "justificacion" in prompt
    assert "Nunca" in prompt


@pytest.mark.asyncio
async def test_empty_criteria_is_rejected() -> None:
    with pytest.raises(ValidationError):
        await EvaluatorService(StubGenerator([])).evaluate(
            question="P", criteria=[], answer="R"
        )
