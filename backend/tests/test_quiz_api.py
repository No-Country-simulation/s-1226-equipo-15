import pytest
from pydantic import ValidationError

from app.schemas.quiz_api import AttemptCreateRequest, QuizCreateRequest


def test_quiz_request_bounds() -> None:
    assert QuizCreateRequest(topic_id="11111111-1111-1111-1111-111111111111").count == 3
    with pytest.raises(ValidationError):
        QuizCreateRequest(topic_id="11111111-1111-1111-1111-111111111111", count=0)
    with pytest.raises(ValidationError):
        QuizCreateRequest(topic_id="11111111-1111-1111-1111-111111111111", count=11)


def test_attempt_request_limits() -> None:
    payload = {
        "question_id": "11111111-1111-1111-1111-111111111111",
        "session_id": "22222222-2222-2222-2222-222222222222",
        "answer": "x" * 4001,
        "idempotency_key": "corto",
    }
    with pytest.raises(ValidationError):
        AttemptCreateRequest.model_validate(payload)

    valid = AttemptCreateRequest.model_validate(
        {**payload, "answer": "WHERE", "idempotency_key": "clave-valida-123"}
    )
    assert valid.answer == "WHERE"
