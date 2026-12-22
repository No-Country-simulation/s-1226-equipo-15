from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import BaseModel, Field

from app.core.config import Settings
from app.core.llm import (
    DemoTextGenerator,
    GroqTextGenerator,
    create_text_generator,
    parse_json_response,
)


class Grade(BaseModel):
    score: float = Field(ge=0, le=10)
    feedback: str
    rubric_result: dict[str, float]


def test_groq_defaults() -> None:
    settings = Settings(
        _env_file=None, database_url="postgresql+asyncpg://test:test@localhost/test"
    )
    assert settings.llm_base_url == "https://api.groq.com/openai/v1"
    assert settings.llm_model == "openai/gpt-oss-120b"
    assert settings.llm_api_key is None


@pytest.mark.asyncio
async def test_demo_generator_returns_valid_json() -> None:
    result = await DemoTextGenerator().generate([])
    parsed = parse_json_response(result, Grade)
    assert parsed.score == 8.0


def test_create_generator_falls_back_to_demo() -> None:
    settings = Settings(
        _env_file=None, database_url="postgresql+asyncpg://test:test@localhost/test"
    )
    assert isinstance(create_text_generator(settings), DemoTextGenerator)


def test_parse_json_strips_markdown_fence() -> None:
    raw = '```json\n{"score": 7.5, "feedback": "bien", "rubric_result": {"claridad": 0.9}}\n```'
    parsed = parse_json_response(raw, Grade)
    assert parsed.score == 7.5
    assert Decimal("0.9") == Decimal(str(parsed.rubric_result["claridad"]))


@pytest.mark.parametrize(
    "raw", ["no es json", '{"score": 12, "feedback": "x", "rubric_result": {}}']
)
def test_parse_json_rejects_invalid_output(raw: str) -> None:
    with pytest.raises(ValueError):
        parse_json_response(raw, Grade)


def test_groq_generator_requires_key() -> None:
    settings = Settings(
        _env_file=None, database_url="postgresql+asyncpg://test:test@localhost/test"
    )
    with pytest.raises(ValueError):
        GroqTextGenerator(settings)
