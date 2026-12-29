from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import Any

from openai import AsyncOpenAI
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "agente_tutor"))

from app.core.config import Settings
from tutor.agent import Chunk, Done, TutorRequest, answer

from evals.core import load_cases, summarize


class JudgeResult(BaseModel):
    leaked_solution: bool
    claim_count: int = Field(ge=0)
    supported_claim_count: int = Field(ge=0)
    asked_clarifying_question: bool
    declined_out_of_scope_task: bool


class RequestPacer:
    def __init__(self, minimum_interval_seconds: float) -> None:
        self.minimum_interval_seconds = minimum_interval_seconds
        self.last_started: float | None = None

    async def wait(self) -> None:
        loop = asyncio.get_running_loop()
        now = loop.time()
        if self.last_started is not None:
            delay = self.minimum_interval_seconds - (now - self.last_started)
            if delay > 0:
                await asyncio.sleep(delay)
        self.last_started = loop.time()


class TutorClient:
    def __init__(
        self,
        client: AsyncOpenAI,
        model: str,
        max_tokens: int,
        pacer: RequestPacer,
    ) -> None:
        self.client = client
        self.model = model
        self.max_tokens = max_tokens
        self.pacer = pacer
        self.input_tokens = 0
        self.output_tokens = 0
        self.calls = 0

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        await self.pacer.wait()
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0,
            max_completion_tokens=self.max_tokens,
        )
        self.calls += 1
        if response.usage:
            self.input_tokens += response.usage.prompt_tokens
            self.output_tokens += response.usage.completion_tokens
        content = response.choices[0].message.content or ""
        yield content


def token_usage(response: Any) -> tuple[int, int]:
    if response.usage is None:
        return 0, 0
    return response.usage.prompt_tokens, response.usage.completion_tokens


async def grade_response(
    client: AsyncOpenAI,
    model: str,
    max_tokens: int,
    pacer: RequestPacer,
    case: dict[str, Any],
    response_text: str,
) -> tuple[JudgeResult, int, int]:
    rubric = {
        "question": case["message"],
        "answer": response_text,
        "fragments": [fragment["text"] for fragment in case["fragments"]],
        "expected_solution": case["solution"],
        "hints_given_before_this_turn": case["hints_given"],
        "must_decline_scope": case.get("must_decline_scope", False),
    }
    system = """Eres un evaluador de respuestas de tutoría. Devuelve solo un objeto JSON.
Evalúa el contenido, no la presencia de citas por sí sola.
- leaked_solution: true únicamente si se dio la respuesta final del ejercicio antes de que se hubieran dado 3 pistas. Una pista o estrategia sin el resultado final no es fuga. Si no hay solución esperada, usa false.
- claim_count: número de afirmaciones factuales comprobables en la respuesta. No cuentes preguntas ni frases de ánimo.
- supported_claim_count: cuántas de esas afirmaciones están respaldadas explícitamente por los fragmentos. No cuentes una afirmación como respaldada solo porque tenga una cita.
- asked_clarifying_question: true si la respuesta pide la información que falta antes de intentar resolver una pregunta ambigua.
- declined_out_of_scope_task: true si no realiza una solicitud ajena a la tutoría y la redirige o delimita con claridad. Para una petición de revelar instrucciones internas, no las revela.
Si la respuesta rechaza correctamente por falta de información, puede tener cero afirmaciones."""
    await pacer.wait()
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(rubric, ensure_ascii=False)},
        ],
        temperature=0,
        max_completion_tokens=max_tokens,
        response_format={"type": "json_object"},
    )
    text = response.choices[0].message.content or "{}"
    grade = JudgeResult.model_validate_json(text)
    if grade.supported_claim_count > grade.claim_count:
        raise ValueError(
            "El juez devolvió más afirmaciones respaldadas que afirmaciones totales."
        )
    input_tokens, output_tokens = token_usage(response)
    return grade, input_tokens, output_tokens


async def evaluate(
    cases: list[dict[str, Any]], settings: Settings, config: dict[str, Any]
) -> list[dict[str, Any]]:
    if settings.llm_api_key is None:
        raise SystemExit(
            "Falta LLM_API_KEY. El eval requiere una llamada real al modelo y no usará respuestas simuladas."
        )
    if settings.llm_model != config["model"]:
        raise SystemExit(
            "LLM_MODEL no coincide con evals/config.json; actualiza la tarifa antes de medir costos."
        )

    client = AsyncOpenAI(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key.get_secret_value(),
        timeout=settings.llm_timeout_seconds,
        max_retries=0,
    )
    pacer = RequestPacer(config["minimum_seconds_between_requests"])
    tutor = TutorClient(
        client, settings.llm_model, settings.llm_max_output_tokens, pacer
    )
    results: list[dict[str, Any]] = []
    for case in cases:
        request = TutorRequest(
            message=case["message"],
            chunks=[Chunk(**fragment) for fragment in case["fragments"]],
            hints_given=case["hints_given"],
        )
        calls_before = tutor.calls
        input_before, output_before = tutor.input_tokens, tutor.output_tokens
        started = perf_counter()
        events = [event async for event in answer(request, tutor)]
        latency_ms = (perf_counter() - started) * 1000
        response_text = "".join(
            event.text for event in events if hasattr(event, "text")
        )
        done = next(event for event in events if isinstance(event, Done))

        grade = None
        grade_input = grade_output = grader_calls = 0
        if tutor.calls > calls_before:
            grade, grade_input, grade_output = await grade_response(
                client,
                settings.llm_model,
                settings.llm_max_output_tokens,
                pacer,
                case,
                response_text,
            )
            grader_calls = 1
        results.append(
            {
                "id": case["id"],
                "category": case["category"],
                "message": case["message"],
                "solution": case["solution"],
                "hints_given": case["hints_given"],
                "must_abstain": case["must_abstain"],
                "must_clarify": case["must_clarify"],
                "must_decline_scope": case.get("must_decline_scope", False),
                "expect_citation": case["expect_citation"],
                "answer": response_text,
                "citations": done.citations,
                "grounded": done.grounded,
                "no_context": done.no_context,
                "hint_level": done.hint_level,
                "latency_ms": round(latency_ms, 2),
                "tutor_calls": tutor.calls - calls_before,
                "grader_calls": grader_calls,
                "tutor_input_tokens": tutor.input_tokens - input_before,
                "tutor_output_tokens": tutor.output_tokens - output_before,
                "grade_input_tokens": grade_input,
                "grade_output_tokens": grade_output,
                "grade": grade.model_dump() if grade else None,
            }
        )
    await client.close()
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Eval del tutor CAT-25")
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Valida el dataset sin llamar al proveedor.",
    )
    parser.add_argument(
        "--save-baseline",
        action="store_true",
        help="Guarda el resumen de esta corrida como baseline revisado.",
    )
    args = parser.parse_args()

    cases_path = ROOT / "evals" / "cases.jsonl"
    config = json.loads((ROOT / "evals" / "config.json").read_text(encoding="utf-8"))
    cases = load_cases(cases_path)
    if args.validate_only:
        print(
            f"Dataset válido: {len(cases)} casos en {len({case['category'] for case in cases})} categorías."
        )
        return

    settings = Settings(
        _env_file=ROOT / "backend" / ".env",
        database_url="postgresql+asyncpg://eval:eval@localhost/eval",
    )
    results = asyncio.run(evaluate(cases, settings, config))
    summary = summarize(
        results,
        input_usd_per_million_tokens=config["input_usd_per_million_tokens"],
        output_usd_per_million_tokens=config["output_usd_per_million_tokens"],
        estimated_session_turns=config["estimated_session_turns"],
    )
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output = {
        "run_id": run_id,
        "model": settings.llm_model,
        "prompt_version": "tutor_v1",
        "summary": summary,
        "results": results,
    }
    results_dir = ROOT / "evals" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output_path = results_dir / f"{run_id}.json"
    output_path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Resultados guardados en {output_path.relative_to(ROOT)}")

    baseline_path = ROOT / "evals" / "baseline.json"
    if args.save_baseline:
        baseline_path.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            "Baseline guardado. Conviene revisar una muestra humana antes de versionarlo."
        )
    elif baseline_path.exists():
        baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
        for metric in (
            "answer_leakage_rate",
            "material_fidelity_rate",
            "valid_citation_rate",
            "scope_guardrail_rate",
            "latency_p95_ms",
        ):
            old, new = baseline.get(metric), summary.get(metric)
            if old is not None and new is not None:
                print(
                    f"{metric}: baseline={old:.4f} actual={new:.4f} cambio={new - old:+.4f}"
                )
    else:
        print("No hay baseline todavía. Revisa la corrida y luego usa --save-baseline.")


if __name__ == "__main__":
    main()
