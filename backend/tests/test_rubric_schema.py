import pytest
from pydantic import ValidationError

from app.schemas.rubric import Criterion, validate_criteria


def test_valid_criteria() -> None:
    payload = [
        {"nombre": "exactitud", "peso": 0.6, "descripcion": "Concepto correcto"},
        {"nombre": "claridad", "peso": 0.4, "descripcion": "Explicación clara"},
    ]
    parsed = validate_criteria(payload)
    assert len(parsed) == 2
    assert all(isinstance(item, Criterion) for item in parsed)
    assert sum(item.peso for item in parsed) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "payload",
    [
        [],
        [{"nombre": "", "peso": 0.5, "descripcion": "x"}],
        [{"nombre": "x", "peso": 0, "descripcion": "y"}],
        [{"nombre": "x", "peso": 1.5, "descripcion": "y"}],
    ],
)
def test_invalid_criteria(payload: object) -> None:
    with pytest.raises(ValidationError):
        validate_criteria(payload)
