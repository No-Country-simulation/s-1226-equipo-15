from __future__ import annotations

import json
from pathlib import Path
from typing import cast
from uuid import UUID

from openai.types import ResponseFormatJSONObject
from openai.types.chat import ChatCompletionMessageParam

from app.core.llm import LLMBackendError, TextGenerator, parse_json_response
from app.schemas.quiz import Difficulty, GeneratedQuestion, QuizPayload
from app.schemas.retrieval import RetrievedChunk

GENERATOR_PROMPT_VERSION = "generador_v1"
_PROMPT_PATH = (
    Path(__file__).resolve().parents[1]
    / "ai"
    / "prompts"
    / f"{GENERATOR_PROMPT_VERSION}.md"
)
_JSON_OBJECT = cast(ResponseFormatJSONObject, {"type": "json_object"})
_DIFFICULTIES: tuple[Difficulty, ...] = ("facil", "media", "dificil")


def load_generator_prompt() -> str:
    return _PROMPT_PATH.read_text(encoding="utf-8")


def difficulty_for_level(level: float) -> Difficulty:
    if not 0 <= level <= 1:
        raise ValueError("level debe estar entre 0 y 1")
    if level < 0.4:
        return "facil"
    if level < 0.75:
        return "media"
    return "dificil"


class QuizGeneratorService:
    """Genera preguntas ancladas al material, sin FastAPI ni DB."""

    def __init__(self, generator: TextGenerator, *, max_retries: int = 2) -> None:
        if max_retries < 1:
            raise ValueError("max_retries debe ser >= 1")
        self._generator = generator
        self._max_retries = max_retries

    def _messages(
        self,
        *,
        topic_id: UUID,
        level: float,
        fragments: list[RetrievedChunk],
        errors_previos: list[str],
        excluded_prompts: list[str],
        count: int,
        strict: bool,
    ) -> list[ChatCompletionMessageParam]:
        system = load_generator_prompt()
        if strict:
            system += (
                "\nUsa SOLO source_ref de los fragmentos dados y no repitas excluidas."
            )
        target = difficulty_for_level(level)
        allowed = sorted(self._allowed_difficulties(level))

        payload = json.dumps(
            {
                "tema_id": str(topic_id),
                "nivel_dominio": level,
                "dificultad_objetivo": target,
                "dificultades_permitidas": allowed,
                "errores_previos": errors_previos,
                "excluidas": excluded_prompts,
                "cantidad": count,
                "fragmentos": [
                    {"texto": f.text, "source_ref": f.source_ref}
                    for f in fragments
                    if f.source_ref is not None
                ],
            },
            ensure_ascii=False,
        )
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": payload},
        ]

    async def generate(
        self,
        *,
        topic_id: UUID,
        level: float,
        fragments: list[RetrievedChunk],
        errors_previos: list[str] | None = None,
        excluded_prompts: list[str] | None = None,
        count: int = 3,
    ) -> list[GeneratedQuestion]:
        if not 1 <= count <= 10:
            raise ValueError("count debe estar entre 1 y 10")
        difficulty_for_level(level)
        usable = [f for f in fragments if f.source_ref is not None]
        if not usable:
            raise ValueError(
                "Se necesitan fragmentos con source_ref para generar preguntas"
            )
        if any(f.topic_id != topic_id for f in usable):
            raise ValueError("Todos los fragmentos deben pertenecer al tema solicitado")

        allowed_sources = {f.source_ref for f in usable}
        allowed_difficulties = self._allowed_difficulties(level)
        excluded = {p.strip().casefold() for p in (excluded_prompts or [])}

        for attempt in range(self._max_retries):
            messages = self._messages(
                topic_id=topic_id,
                level=level,
                fragments=usable,
                errors_previos=errors_previos or [],
                excluded_prompts=excluded_prompts or [],
                count=count,
                strict=attempt > 0,
            )
            try:
                raw = await self._generator.generate(
                    messages, response_format=_JSON_OBJECT
                )
            except LLMBackendError:
                return []
            try:
                payload = parse_json_response(raw, QuizPayload)
            except ValueError:
                continue

            seen: set[str] = set()
            valid: list[GeneratedQuestion] = []
            for question in payload.questions:
                key = question.prompt.strip().casefold()
                if key in excluded or key in seen:
                    continue
                if question.source_ref not in allowed_sources:
                    continue
                if question.difficulty not in allowed_difficulties:
                    continue
                if (
                    question.type == "multiple_choice"
                    and not 2 <= len(question.options) <= 4
                ):
                    continue
                if question.type == "short_answer" and question.options:
                    continue
                seen.add(key)
                valid.append(question)
            if valid:
                return valid[:count]
        return []

    @staticmethod
    def _allowed_difficulties(level: float) -> set[Difficulty]:
        target = difficulty_for_level(level)
        index = _DIFFICULTIES.index(target)
        allowed = {target}
        if index > 0:
            allowed.add(_DIFFICULTIES[index - 1])
        if index < len(_DIFFICULTIES) - 1:
            allowed.add(_DIFFICULTIES[index + 1])
        return allowed
