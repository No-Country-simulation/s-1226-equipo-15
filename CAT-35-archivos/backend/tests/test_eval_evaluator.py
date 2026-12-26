"""CAT-35 · El set dorado está completo y las métricas se calculan bien."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from app.core.llm import LLMBackendError
from scripts.eval_evaluator import (
    Case,
    Outcome,
    load_cases,
    load_questions,
    run,
    summarize,
)


def _case(human: float, reviewer: str = "ana") -> Case:
    return Case("r01", "q1", "correcta", "LIMIT", human, reviewer)


def test_golden_set_cubre_los_casos_pedidos() -> None:
    cases = load_cases()
    assert len({c.id for c in cases}) == len(cases) >= 40
    assert set(Counter(c.category for c in cases)) == {
        "correcta",
        "parcial",
        "incorrecta",
        "vacia",
        "fuera_de_tema",
        "manipulacion",
    }


def test_preguntas_y_rubricas_son_las_de_los_seeds() -> None:
    seeds = Path(__file__).resolve().parents[1] / "seeds"
    sql = (seeds / "004_rubrics_questions.sql").read_text(encoding="utf-8")
    for question in load_questions().values():
        assert question["pregunta"] in sql
        for criterion in question["rubrica"]:
            assert criterion["descripcion"] in sql


def test_lee_csv_de_excel_en_espanol(tmp_path: Path) -> None:
    path = tmp_path / "set.csv"
    path.write_text(
        "id;pregunta_id;categoria;respuesta;puntaje_criterio_1;"
        "puntaje_criterio_2;motivo;revisado_por\n"
        "r01;q1;parcial;LIMIT;0,5;1;x;ana\n",
        encoding="utf-8-sig",
    )
    assert load_cases(path)[0].human == 0.7


def test_metricas_y_veredictos() -> None:
    ok = Outcome(_case(0.5), 0.65)  # justo en la tolerancia
    bad = Outcome(_case(0.0), 1.0)
    assert ok.agrees and not bad.agrees
    assert summarize([ok] * 4 + [bad])["verdict"] == "CUMPLE"
    assert summarize([ok, bad])["verdict"] == "NO CUMPLE"
    assert summarize([Outcome(_case(0.5, ""), 0.5)])["verdict"] == "PROVISIONAL"
    assert summarize([ok, Outcome(_case(0.0), None)])["verdict"] == "INCOMPLETO"
    assert not Outcome(_case(0.0), 0.0, invalid=True).agrees


class _Down:
    async def generate(self, messages: Any, *, response_format: Any = None) -> str:
        raise LLMBackendError()


class _Broken:
    async def generate(self, messages: Any, *, response_format: Any = None) -> str:
        return json.dumps({"score": 8})


async def test_un_fallo_no_se_cuenta_como_nota_cero() -> None:
    assert (await run([_case(0.0)], _Down()))[0].ai is None
    broken = (await run([_case(0.0)], _Broken()))[0]
    assert broken.invalid and not broken.agrees
