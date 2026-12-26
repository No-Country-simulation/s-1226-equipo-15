"""CAT-35 · Acuerdo entre el evaluador de IA y la corrección humana.

Uso (desde backend/, con LLM_API_KEY en .env):
    python -m scripts.eval_evaluator
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.core.llm import LLMBackendError, TextGenerator, create_text_generator
from app.services.evaluator import EVALUATOR_PROMPT_VERSION, EvaluatorService

EVALS = Path(__file__).resolve().parents[1] / "evals"
TOLERANCE = 0.15
TARGET = 0.80


@dataclass
class Case:
    id: str
    question_id: str
    category: str
    answer: str
    human: float
    reviewer: str


@dataclass
class Outcome:
    case: Case
    ai: float | None  # None: el proveedor falló, no hay nota que comparar
    invalid: bool = False  # el evaluador no logró una salida válida

    @property
    def diff(self) -> float:
        assert self.ai is not None
        return abs(self.ai - self.case.human)

    @property
    def agrees(self) -> bool:
        return not self.invalid and self.diff <= TOLERANCE + 1e-9


def load_questions() -> dict[str, Any]:
    text = (EVALS / "golden" / "preguntas.json").read_text(encoding="utf-8")
    return dict(json.loads(text))


def load_cases(path: Path = EVALS / "golden" / "respuestas.csv") -> list[Case]:
    questions = load_questions()
    text = path.read_text(encoding="utf-8-sig")
    # Excel en español puede guardar con ";" y coma decimal.
    delimiter = ";" if ";" in text.splitlines()[0] else ","
    cases = []
    for row in csv.DictReader(text.splitlines(keepends=True), delimiter=delimiter):
        rubric = questions[row["pregunta_id"]]["rubrica"]
        scores = [
            float(row[f"puntaje_criterio_{i}"].replace(",", "."))
            for i in range(1, len(rubric) + 1)
        ]
        if not all(0 <= s <= 1 for s in scores):
            raise ValueError(f"{row['id']}: los puntajes van de 0 a 1")
        human = sum(s * c["peso"] for s, c in zip(scores, rubric, strict=True))
        cases.append(
            Case(
                id=row["id"],
                question_id=row["pregunta_id"],
                category=row["categoria"],
                answer=row["respuesta"],
                human=round(human, 4),
                reviewer=row["revisado_por"].strip(),
            )
        )
    return cases


class _Tracker:
    """Distingue un fallo del proveedor de una salida inválida del modelo."""

    def __init__(self, inner: TextGenerator) -> None:
        self.inner = inner
        self.failed = False

    async def generate(self, messages: Any, *, response_format: Any = None) -> str:
        try:
            return await self.inner.generate(messages, response_format=response_format)
        except LLMBackendError:
            self.failed = True
            raise


async def run(
    cases: Sequence[Case], generator: TextGenerator, pause: float = 0
) -> list[Outcome]:
    tracker = _Tracker(generator)
    service = EvaluatorService(tracker)
    questions = load_questions()
    outcomes: list[Outcome] = []
    for number, case in enumerate(cases, start=1):
        if number > 1:
            await asyncio.sleep(pause)
        tracker.failed = False
        question = questions[case.question_id]
        result = await service.evaluate(
            question=question["pregunta"],
            criteria=question["rubrica"],
            answer=case.answer,
        )
        invalid = result.error_type == "evaluacion_no_disponible"
        ai = None if tracker.failed else result.score
        outcomes.append(Outcome(case, ai, invalid))
        shown = "fallo del proveedor" if ai is None else f"IA {ai:.2f}"
        print(f"[{number}/{len(cases)}] {case.id} humano {case.human:.2f} · {shown}")
    return outcomes


def summarize(outcomes: Sequence[Outcome]) -> dict[str, Any]:
    done = [o for o in outcomes if o.ai is not None]
    agreement = sum(o.agrees for o in done) / len(done) if done else 0.0
    mean_error = sum(o.diff for o in done) / len(done) if done else 0.0
    if len(done) < len(outcomes):
        verdict = "INCOMPLETO"
    elif agreement < TARGET:
        verdict = "NO CUMPLE"
    elif not all(o.case.reviewer for o in outcomes):
        verdict = "PROVISIONAL"
    else:
        verdict = "CUMPLE"
    return {
        "done": done,
        "agreement": agreement,
        "mean_error": mean_error,
        "verdict": verdict,
    }


def report(outcomes: Sequence[Outcome], model: str, dataset_hash: str) -> str:
    s = summarize(outcomes)
    done: list[Outcome] = s["done"]
    reviewed = sum(bool(o.case.reviewer) for o in outcomes)
    lines = [
        "# Eval del evaluador contra corrección humana",
        "",
        f"- Fecha (UTC): {datetime.now(UTC):%Y-%m-%d %H:%M}",
        f"- Modelo: `{model}` · Prompt: `{EVALUATOR_PROMPT_VERSION}`",
        f"- Set: `{dataset_hash}` · Revisadas: {reviewed}/{len(outcomes)}",
        f"- Evaluadas: {len(done)}/{len(outcomes)}",
        f"- **Acuerdo (diferencia ≤ {TOLERANCE}): {s['agreement']:.1%}**",
        f"- Objetivo: ≥ {TARGET:.0%}",
        f"- Error medio absoluto: {s['mean_error']:.3f}",
        f"- Salidas inválidas (cuentan como desacuerdo): {sum(o.invalid for o in done)}",
        f"- **Resultado: {s['verdict']}**",
        "",
        "## Acuerdo por categoría",
        "",
        "| Categoría | Acuerdo |",
        "| -- | -- |",
    ]
    for category in sorted({o.case.category for o in done}):
        group = [o for o in done if o.case.category == category]
        lines.append(f"| {category} | {sum(o.agrees for o in group)}/{len(group)} |")
    lines += [
        "",
        "## Mayores discrepancias",
        "",
        "| Caso | Categoría | Humano | IA | Diferencia |",
        "| -- | -- | -- | -- | -- |",
    ]
    worst = sorted(done, key=lambda o: (o.invalid, o.diff), reverse=True)[:8]
    for o in worst:
        note = " (salida inválida)" if o.invalid else ""
        lines.append(
            f"| {o.case.id}{note} | {o.case.category} | {o.case.human:.2f} "
            f"| {o.ai:.2f} | {o.diff:.2f} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pausa",
        type=float,
        default=10,
        help="segundos entre casos (límites de Groq Free)",
    )
    args = parser.parse_args()
    settings = get_settings()
    if settings.llm_api_key is None:
        print("Falta LLM_API_KEY: sin modelo real no hay nada que medir.")
        return 2
    cases = load_cases()
    outcomes = asyncio.run(run(cases, create_text_generator(settings), args.pausa))
    data = (EVALS / "golden" / "respuestas.csv").read_bytes()
    text = report(outcomes, settings.llm_model, hashlib.sha256(data).hexdigest()[:12])
    stamp = f"{datetime.now(UTC):%Y%m%d-%H%M}"
    target = EVALS / "results" / f"{EVALUATOR_PROMPT_VERSION}-{stamp}.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    print(f"\n{text}\nGuardado en {target}")
    return {"CUMPLE": 0, "PROVISIONAL": 0, "NO CUMPLE": 1, "INCOMPLETO": 2}[
        summarize(outcomes)["verdict"]
    ]


if __name__ == "__main__":
    raise SystemExit(main())
