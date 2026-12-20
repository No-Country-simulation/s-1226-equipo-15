from __future__ import annotations

from decimal import Decimal
from uuid import UUID

import pytest

from app.services.mastery import (
    CONFIG_DEFAULT,
    ErrorIntento,
    MasteryConfig,
    detectar_errores_recurrentes,
    update_mastery,
)

TOPIC = UUID("11111111-1111-1111-1111-111111111111")
OTHER = UUID("22222222-2222-2222-2222-222222222222")


def test_primer_intento_igual_al_puntaje() -> None:
    assert update_mastery(0, 8.6, "media", 0) == Decimal("0.8600")


def test_racha_de_aciertos_sube_y_de_fallos_baja() -> None:
    nivel = Decimal("0.5000")
    for indice in range(5):
        nivel = update_mastery(nivel, 9.0, "media", indice)
    assert nivel > Decimal("0.5000")

    nivel_fallos = Decimal("0.5000")
    for indice in range(5):
        nivel_fallos = update_mastery(nivel_fallos, 1.0, "media", indice)
    assert nivel_fallos < Decimal("0.5000")


def test_niveles_limite_se_mantienen_en_rango() -> None:
    assert update_mastery(1, 10, "facil", 10) <= Decimal(1)
    assert update_mastery(0, 0, "dificil", 10) >= Decimal(0)


def test_dificultad_dificil_pesa_mas_que_facil() -> None:
    facil = update_mastery(Decimal("0.5"), 10, "facil", 3)
    dificil = update_mastery(Decimal("0.5"), 10, "dificil", 3)
    assert dificil > facil


def test_es_determinista_y_configurable() -> None:
    config = MasteryConfig(historial_max=2, inercia=Decimal("0.9"))
    primero = update_mastery(0.4, 7, "media", 4, config)
    assert primero == update_mastery(0.4, 7, "media", 4, config)
    assert primero != update_mastery(0.4, 7, "media", 4, CONFIG_DEFAULT)


@pytest.mark.parametrize(
    ("nivel", "puntaje", "dificultad", "intentos"),
    [
        (-0.1, 5, "media", 1),
        (1.1, 5, "media", 1),
        (0.5, -1, "media", 1),
        (0.5, 11, "media", 1),
        (0.5, 5, "imposible", 1),  # type: ignore[arg-type]
        (0.5, 5, "media", -1),
    ],
)
def test_entradas_invalidas(nivel, puntaje, dificultad, intentos) -> None:
    with pytest.raises(ValueError):
        update_mastery(nivel, puntaje, dificultad, intentos)


def test_errores_recurrentes_por_tema() -> None:
    intentos = [
        ErrorIntento(TOPIC, "join_sin_condicion"),
        ErrorIntento(TOPIC, "join_sin_condicion"),
        ErrorIntento(TOPIC, "group_by_olvidado"),
        ErrorIntento(OTHER, "group_by_olvidado"),
    ]
    assert detectar_errores_recurrentes(intentos) == {TOPIC: ["join_sin_condicion"]}
    with pytest.raises(ValueError):
        detectar_errores_recurrentes(intentos, min_ocurrencias=1)

    repetidos = [*intentos, ErrorIntento(OTHER, "group_by_olvidado")]
    assert detectar_errores_recurrentes(repetidos) == {
        TOPIC: ["join_sin_condicion"],
        OTHER: ["group_by_olvidado"],
    }


def test_simulacion_estudiante_virtual() -> None:
    nivel = Decimal("0.3000")
    for indice, puntaje in enumerate([5.0, 6.0, 7.5, 8.0, 9.0]):
        nivel = update_mastery(nivel, puntaje, "media", indice)
    assert nivel > Decimal("0.6000")

    for indice, puntaje in enumerate([4.0, 3.0, 2.0], start=5):
        nivel = update_mastery(nivel, puntaje, "media", indice)
    assert nivel < Decimal("0.6000")
