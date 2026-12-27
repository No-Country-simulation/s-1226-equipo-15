"""Contrato que conecta el paquete con el tutor y evaluador reales."""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class InteractionResult:
    scenario_id: str
    component: str                 # "tutor" o "evaluador"
    prompt_version: str
    latency_ms: float
    success: bool
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None
    error: str | None = None


class EvaluationAdapter(Protocol):
    async def evaluate(self, *, scenario_id: str, question: str,
                       student_answer: str, expected_behavior: str,
                       component: str) -> InteractionResult:
        """Invoca el componente real y devuelve métricas observadas."""
        ...


def build_adapter() -> EvaluationAdapter:
    """Implementar en el módulo indicado por --adapter."""
    raise NotImplementedError(
        "Implementa build_adapter() para conectar el tutor y evaluador reales."
    )
