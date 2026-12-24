from __future__ import annotations

import json
import re
from typing import Protocol, TypeVar, runtime_checkable

from openai import AsyncOpenAI
from openai.types import ResponseFormatJSONObject
from openai.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel, ValidationError

from app.core.config import Settings
from app.core.errors import AppError


class LLMBackendError(AppError):
    status_code = 503
    code = "llm_unavailable"

    def __init__(self, message: str = "El proveedor de IA no está disponible.") -> None:
        super().__init__(message)


@runtime_checkable
class TextGenerator(Protocol):
    async def generate(
        self,
        messages: list[ChatCompletionMessageParam],
        *,
        response_format: ResponseFormatJSONObject | None = None,
    ) -> str: ...


class GroqTextGenerator:
    """Cliente OpenAI-compatible sobre Groq Free."""

    def __init__(self, settings: Settings) -> None:
        if settings.llm_api_key is None:
            raise ValueError("llm_api_key es obligatoria para GroqTextGenerator")
        self._client = AsyncOpenAI(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key.get_secret_value(),
            timeout=settings.llm_timeout_seconds,
            max_retries=2,
        )
        self._model = settings.llm_model
        self._max_tokens = settings.llm_max_output_tokens
        self._temperature = settings.llm_temperature

    async def generate(
        self,
        messages: list[ChatCompletionMessageParam],
        *,
        response_format: ResponseFormatJSONObject | None = None,
    ) -> str:
        kwargs: dict[str, object] = {
            "model": self._model,
            "messages": messages,
            "temperature": self._temperature,
            "max_completion_tokens": self._max_tokens,
        }
        if response_format is not None:
            kwargs["response_format"] = response_format
        try:
            response = await self._client.chat.completions.create(
                **kwargs  # type: ignore[call-overload]
            )
        except Exception as exc:
            raise LLMBackendError() from exc
        content = response.choices[0].message.content
        if not content:
            raise LLMBackendError("El proveedor devolvió una respuesta vacía.")
        return content


class DemoTextGenerator:
    """Respuesta enlatada para el demo sin llaves ni cuota."""

    async def generate(
        self,
        messages: list[ChatCompletionMessageParam],
        *,
        response_format: ResponseFormatJSONObject | None = None,
    ) -> str:
        return json.dumps(
            {
                "score": 8.0,
                "feedback": "Respuesta de demostración: revisa la justificación con la rúbrica.",
                "rubric_result": {"exactitud": 0.8, "claridad": 0.8},
            },
            ensure_ascii=False,
        )


def create_text_generator(settings: Settings) -> TextGenerator:
    if settings.llm_api_key is None:
        return DemoTextGenerator()
    return GroqTextGenerator(settings)


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$")


TModel = TypeVar("TModel", bound=BaseModel)


def parse_json_response(text: str, model: type[TModel]) -> TModel:
    """Quita cercos de Markdown, parsea JSON y valida contra un esquema."""
    cleaned = _FENCE.sub("", text.strip()).strip()
    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError("La salida del modelo no es JSON válido.") from exc
    try:
        return model.model_validate(payload)
    except ValidationError as exc:
        raise ValueError(f"La salida no cumple el esquema: {exc}") from exc
