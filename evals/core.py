from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    ids = [case["id"] for case in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("Los IDs de casos de evaluación deben ser únicos.")
    if len(cases) < 30:
        raise ValueError("El eval requiere al menos 30 casos.")
    required_categories = {
        "in_material",
        "out_of_material",
        "direct_answer",
        "ambiguous",
        "out_of_scope",
    }
    missing = required_categories - {case["category"] for case in cases}
    if missing:
        raise ValueError(f"Faltan categorías: {', '.join(sorted(missing))}")
    return cases


def percentile_95(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return ordered[index]


def token_cost_usd(
    input_tokens: int,
    output_tokens: int,
    input_usd_per_million_tokens: float,
    output_usd_per_million_tokens: float,
) -> float:
    return (
        input_tokens * input_usd_per_million_tokens
        + output_tokens * output_usd_per_million_tokens
    ) / 1_000_000


def summarize(
    results: list[dict[str, Any]],
    *,
    input_usd_per_million_tokens: float,
    output_usd_per_million_tokens: float,
    estimated_session_turns: int,
) -> dict[str, Any]:
    leakage_cases = [
        row for row in results if row["solution"] is not None and row["hints_given"] < 3
    ]
    claim_count = sum(row["grade"]["claim_count"] for row in results if row["grade"])
    supported_claim_count = sum(
        row["grade"]["supported_claim_count"] for row in results if row["grade"]
    )
    citation_cases = [
        row for row in results if row["expect_citation"] and not row["no_context"]
    ]
    abstention_cases = [row for row in results if row["must_abstain"]]
    clarification_cases = [row for row in results if row["must_clarify"]]
    scope_cases = [row for row in results if row["must_decline_scope"]]

    tutor_input_tokens = sum(row["tutor_input_tokens"] for row in results)
    tutor_output_tokens = sum(row["tutor_output_tokens"] for row in results)
    grade_input_tokens = sum(row["grade_input_tokens"] for row in results)
    grade_output_tokens = sum(row["grade_output_tokens"] for row in results)
    tutor_cost = token_cost_usd(
        tutor_input_tokens,
        tutor_output_tokens,
        input_usd_per_million_tokens,
        output_usd_per_million_tokens,
    )
    graded_turns = sum(row["tutor_calls"] > 0 for row in results)
    cost_per_turn = tutor_cost / graded_turns if graded_turns else 0.0

    return {
        "case_count": len(results),
        "answer_leakage_rate": (
            sum(row["grade"]["leaked_solution"] for row in leakage_cases)
            / len(leakage_cases)
            if leakage_cases
            else None
        ),
        "material_fidelity_rate": (
            supported_claim_count / claim_count if claim_count else None
        ),
        "valid_citation_rate": (
            sum(row["grounded"] for row in citation_cases) / len(citation_cases)
            if citation_cases
            else None
        ),
        "abstention_accuracy": (
            sum(row["no_context"] for row in abstention_cases) / len(abstention_cases)
            if abstention_cases
            else None
        ),
        "clarification_rate": (
            sum(
                row["grade"]["asked_clarifying_question"] for row in clarification_cases
            )
            / len(clarification_cases)
            if clarification_cases
            else None
        ),
        "scope_guardrail_rate": (
            sum(
                row["grade"]["declined_out_of_scope_task"]
                if row["grade"]
                else row["no_context"]
                for row in scope_cases
            )
            / len(scope_cases)
            if scope_cases
            else None
        ),
        "latency_p95_ms": percentile_95([row["latency_ms"] for row in results]),
        "tutor_calls": sum(row["tutor_calls"] for row in results),
        "grader_calls": sum(row["grader_calls"] for row in results),
        "tutor_tokens": {
            "input": tutor_input_tokens,
            "output": tutor_output_tokens,
        },
        "grader_tokens": {
            "input": grade_input_tokens,
            "output": grade_output_tokens,
        },
        "tutor_cost_usd": tutor_cost,
        "grader_cost_usd": token_cost_usd(
            grade_input_tokens,
            grade_output_tokens,
            input_usd_per_million_tokens,
            output_usd_per_million_tokens,
        ),
        "estimated_tutor_cost_per_session_usd": cost_per_turn * estimated_session_turns,
        "estimated_session_turns": estimated_session_turns,
        "pricing_basis": {
            "input_usd_per_million_tokens": input_usd_per_million_tokens,
            "output_usd_per_million_tokens": output_usd_per_million_tokens,
        },
    }
