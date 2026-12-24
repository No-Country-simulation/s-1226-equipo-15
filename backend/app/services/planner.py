from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal, cast
from uuid import UUID

from openai.types.chat import ChatCompletionMessageParam

from app.core.llm import LLMBackendError, TextGenerator

Action = Literal["repasar", "reforzar", "avanzar", "hacer_quiz"]

SPACED_REVIEW_DAYS = 7
PREREQUISITE_LEVEL = 0.7
WEAK_LEVEL = 0.6
MASTERED_LEVEL = 0.8


@dataclass(frozen=True)
class TopicProfile:
    id: UUID
    title: str
    level: float
    attempts_count: int
    last_practiced_at: datetime | None = None
    prerequisite_ids: tuple[UUID, ...] = ()
    recurrent_errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class StudentProfile:
    student_id: UUID
    topics: list[TopicProfile]
    now: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True)
class PlanStep:
    topic_id: UUID
    title: str
    action: Action
    reason: str
    priority: float


def _days_since(value: datetime | None, now: datetime) -> int | None:
    if value is None:
        return None
    delta = now - value
    return max(0, delta.days)


class PlannerService:
    """Reglas deterministas de siguiente paso; la IA solo redacta motivos."""

    def __init__(self, generator: TextGenerator | None = None) -> None:
        self._generator = generator

    @staticmethod
    def _reason(profile: TopicProfile, action: Action, days: int | None) -> str:
        pct = round(profile.level * 100)
        errors = ", ".join(profile.recurrent_errors)
        if action == "reforzar":
            base = f"Tu dominio en {profile.title} es {pct}%"
            return (
                f"{base} y se repite {errors}."
                if errors
                else f"{base}; conviene reforzarlo."
            )
        if action == "repasar":
            when = f"hace {days} días" if days is not None else "todavía no"
            return f"Repasa {profile.title}: lo practicaste {when} y necesitas consolidarlo."
        if action == "avanzar":
            return (
                f"Empieza por {profile.title}: es el siguiente tema sin prerrequisitos pendientes."
                if profile.attempts_count == 0
                else f"Avanza en {profile.title}: ya dominas los prerrequisitos ({pct}%)."
            )
        return f"Haz un quiz de {profile.title} para consolidar tu {pct}% de dominio."

    def plan(self, profile: StudentProfile) -> list[PlanStep]:
        for topic in profile.topics:
            if not 0 <= topic.level <= 1:
                raise ValueError("topic.level debe estar entre 0 y 1")
            if topic.attempts_count < 0:
                raise ValueError("topic.attempts_count no puede ser negativo")

        by_id = {topic.id: topic for topic in profile.topics}
        steps: list[PlanStep] = []
        for topic in profile.topics:
            prerequisites_ok = all(
                (by_id[pid].level >= PREREQUISITE_LEVEL if pid in by_id else False)
                for pid in topic.prerequisite_ids
            )
            days = _days_since(topic.last_practiced_at, profile.now)
            needs_spaced = days is not None and days >= SPACED_REVIEW_DAYS
            weak = bool(topic.recurrent_errors) or (
                topic.attempts_count > 0 and topic.level < WEAK_LEVEL
            )

            if not prerequisites_ok:
                continue
            if weak:
                action: Action = "reforzar"
                priority = 2.0 + (1 - topic.level) + 0.3 * len(topic.recurrent_errors)
            elif needs_spaced:
                action = "repasar"
                priority = 1.2 + (1 - topic.level)
            elif topic.level >= MASTERED_LEVEL:
                action = "hacer_quiz"
                priority = 0.8 + (days or 0) / 100
            else:
                action = "avanzar"
                priority = 1.0 + (1 - topic.level)

            steps.append(
                PlanStep(
                    topic_id=topic.id,
                    title=topic.title,
                    action=action,
                    reason=self._reason(topic, action, days),
                    priority=round(priority, 4),
                )
            )

        steps.sort(key=lambda s: (-s.priority, s.title))
        return steps

    async def rewrite_reasons(self, steps: list[PlanStep]) -> list[PlanStep]:
        """La IA solo puede mejorar el texto del motivo, nunca la acción ni el orden."""
        if self._generator is None or not steps:
            return steps
        payload = "\n".join(
            f"- {step.title}: {step.action} | {step.reason}" for step in steps
        )
        messages: list[ChatCompletionMessageParam] = [
            cast(
                "ChatCompletionMessageParam",
                {
                    "role": "system",
                    "content": (
                        "Reescribe cada motivo en una frase breve y motivadora en español. "
                        'Devuelve solo un JSON: {"motivos": {"<tema>": "<motivo>"}}. '
                        "No cambies temas ni acciones, no inventes datos."
                    ),
                },
            ),
            cast("ChatCompletionMessageParam", {"role": "user", "content": payload}),
        ]
        try:
            raw = await self._generator.generate(messages)
        except LLMBackendError:
            return steps
        import json

        try:
            motivos = json.loads(raw).get("motivos", {})
        except (json.JSONDecodeError, AttributeError):
            return steps
        if not isinstance(motivos, dict):
            return steps
        return [
            PlanStep(
                topic_id=s.topic_id,
                title=s.title,
                action=s.action,
                reason=(
                    str(motivos[s.title]).strip()
                    if isinstance(motivos.get(s.title), str)
                    and motivos[s.title].strip()
                    else s.reason
                ),
                priority=s.priority,
            )
            for s in steps
        ]
