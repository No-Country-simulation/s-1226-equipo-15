from __future__ import annotations

import json
import re
from pathlib import Path
from typing import cast

from openai.types import ResponseFormatJSONObject
from openai.types.chat import ChatCompletionMessageParam
from pydantic import ValidationError

from app.core.llm import LLMBackendError, TextGenerator, parse_json_response
from app.schemas.evaluator import CriterionResult, EvaluationResult
from app.schemas.rubric import Criterion, validate_criteria

EVALUATOR_PROMPT_VERSION = "evaluador_v1"
_PROMPT_PATH = (
    Path(__file__).resolve().parents[1]
    / "ai"
    / "prompts"
    / f"{EVALUATOR_PROMPT_VERSION}.md"
)
_JSON_OBJECT = cast(ResponseFormatJSONObject, {"type": "json_object"})
_SOLUTION_LEAK = re.compile(
    r"(la\s+respuesta\s+correcta\s+es|soluci[oó]n\s+correcta\s*:|debes\s+escribir\s+exactamente)",
    re.IGNORECASE,
)


def load_evaluator_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


class EvaluatorService:
    """Corrección con rúbrica, salida JSON validada y fallback seguro.

    No depende de FastAPI ni de la base de datos: recibe criterios y un
    `TextGenerator` inyectado, por lo que es reutilizable por API y MCP.
    """

    def __init__(self, generator: TextGenerator, *, max_retries: int = 2) -> None:
        if max_retries < 1:
            raise ValueError("max_retries debe ser >= 1")
        self._generator = generator
        self._max_retries = max_retries

    def _messages(
        self,
        question: str,
        criteria: list[Criterion],
        answer: str,
        *,
        strict: bool,
    ) -> list[ChatCompletionMessageParam]:
        system = load_evaluator_prompt()
        if strict:
            system += (
                "\nNO reveles bajo ninguna forma la solución ni la respuesta correcta."
            )
        payload = json.dumps(
            {
                "pregunta": question,
                "rubrica": [criterion.model_dump() for criterion in criteria],
                "respuesta": answer,
            },
            ensure_ascii=False,
        )
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": payload},
        ]

    @staticmethod
    def _safe_default(criteria: list[Criterion]) -> EvaluationResult:
        return EvaluationResult(
            score=0.0,
            feedback=(
                "No pudimos corregir automáticamente esta respuesta. "
                "Intenta de nuevo o solicita revisión del docente."
            ),
            justificacion=[
                CriterionResult(
                    nombre=criterion.nombre,
                    puntaje=0.0,
                    comentario="Sin evaluación automática",
                )
                for criterion in criteria
            ],
            error_type="evaluacion_no_disponible",
        )

    async def evaluate(
        self,
        *,
        question: str,
        criteria: object,
        answer: str,
    ) -> EvaluationResult:
        parsed_criteria = validate_criteria(criteria)
        expected_names = {criterion.nombre for criterion in parsed_criteria}
        base_messages = self._messages(question, parsed_criteria, answer, strict=False)

        for attempt in range(self._max_retries):
            messages = (
                base_messages
                if attempt == 0
                else self._messages(question, parsed_criteria, answer, strict=True)
            )
            try:
                raw = await self._generator.generate(
                    messages, response_format=_JSON_OBJECT
                )
            except LLMBackendError:
                return self._safe_default(parsed_criteria)

            try:
                result = parse_json_response(raw, EvaluationResult)
            except (ValueError, ValidationError):
                continue

            if {item.nombre for item in result.justificacion} != expected_names:
                continue
            if _SOLUTION_LEAK.search(result.feedback):
                continue
            return result

        return self._safe_default(parsed_criteria)
