from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Literal
from uuid import UUID

Dificultad = Literal["facil", "media", "dificil"]


@dataclass(frozen=True)
class MasteryConfig:
    """Parámetros de la actualización de dominio.

    `inercia` reduce el peso del historial; `historial_max` limita cuántos
    intentos pasados cuentan, para que los recientes pesen más.
    """

    historial_max: int = 5
    inercia: Decimal = Decimal("0.6")
    pesos: dict[Dificultad, Decimal] = field(
        default_factory=lambda: {
            "facil": Decimal("0.8"),
            "media": Decimal("1.0"),
            "dificil": Decimal("1.2"),
        }
    )
    precision: int = 4

    def __post_init__(self) -> None:
        if self.historial_max < 1:
            raise ValueError("historial_max debe ser >= 1")
        if not Decimal(0) <= self.inercia <= Decimal(1):
            raise ValueError("inercia debe estar entre 0 y 1")
        if not 0 <= self.precision <= 6:
            raise ValueError("precision debe estar entre 0 y 6")
        if set(self.pesos) != {"facil", "media", "dificil"}:
            raise ValueError("pesos debe cubrir facil, media y dificil")
        if any(peso <= 0 for peso in self.pesos.values()):
            raise ValueError("los pesos de dificultad deben ser > 0")


CONFIG_DEFAULT = MasteryConfig()


def _decimal(value: Decimal | float) -> Decimal:
    return Decimal(str(value))


def update_mastery(
    nivel_actual: Decimal | float,
    puntaje: Decimal | float,
    dificultad: Dificultad,
    intentos: int,
    config: MasteryConfig = CONFIG_DEFAULT,
) -> Decimal:
    """Actualiza el nivel (0–1) de forma pura y determinista.

    `puntaje` viene en 0–10 (D14) y se normaliza a 0–1. `intentos` es el
    número de intentos previos: con 0 el nivel queda igual al puntaje.
    """
    nivel = _decimal(nivel_actual)
    score = _decimal(puntaje) / Decimal(10)
    if not Decimal(0) <= nivel <= Decimal(1):
        raise ValueError("nivel_actual debe estar entre 0 y 1")
    if not Decimal(0) <= score <= Decimal(1):
        raise ValueError("puntaje debe estar entre 0 y 10")
    if intentos < 0:
        raise ValueError("intentos no puede ser negativo")
    if dificultad not in config.pesos:
        raise ValueError(f"dificultad debe ser una de {sorted(config.pesos)}")

    peso_previo = Decimal(min(intentos, config.historial_max)) * config.inercia
    peso_nuevo = config.pesos[dificultad]
    total = peso_previo + peso_nuevo
    actualizado = (nivel * peso_previo + score * peso_nuevo) / total

    actualizado = max(Decimal(0), min(Decimal(1), actualizado))
    quantum = Decimal(1).scaleb(-config.precision)
    return actualizado.quantize(quantum, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class ErrorIntento:
    topic_id: UUID
    tipo: str


def detectar_errores_recurrentes(
    intentos: list[ErrorIntento], min_ocurrencias: int = 2
) -> dict[UUID, list[str]]:
    """Agrupa por tema los tipos de error que aparecen 2 o más veces."""
    if min_ocurrencias < 2:
        raise ValueError("min_ocurrencias debe ser >= 2")
    conteos: dict[UUID, Counter[str]] = defaultdict(Counter)
    for intento in intentos:
        conteos[intento.topic_id][intento.tipo] += 1
    return {
        topic: sorted(tipo for tipo, n in conteo.items() if n >= min_ocurrencias)
        for topic, conteo in conteos.items()
        if any(n >= min_ocurrencias for n in conteo.values())
    }
