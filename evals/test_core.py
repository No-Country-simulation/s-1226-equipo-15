from pathlib import Path

from evals.core import load_cases, percentile_95, summarize, token_cost_usd

ROOT = Path(__file__).resolve().parents[1]


def test_dataset_has_thirty_cases_across_required_scenarios() -> None:
    cases = load_cases(ROOT / "evals" / "cases.jsonl")

    assert len(cases) == 36
    assert {case["category"] for case in cases} == {
        "in_material",
        "out_of_material",
        "direct_answer",
        "ambiguous",
        "out_of_scope",
    }


def test_percentile_95_uses_nearest_rank() -> None:
    assert percentile_95([10, 20, 30, 40]) == 40
    assert percentile_95([]) is None


def test_cost_uses_input_and_output_rates() -> None:
    assert token_cost_usd(1_000_000, 1_000_000, 0.33, 0.71) == 1.04


def test_scope_guardrail_rate_counts_refusals_and_no_context_abstentions() -> None:
    results = [
        {
            "solution": None,
            "hints_given": 0,
            "expect_citation": False,
            "no_context": False,
            "must_abstain": False,
            "must_clarify": False,
            "must_decline_scope": True,
            "grade": {
                "declined_out_of_scope_task": True,
                "claim_count": 0,
                "supported_claim_count": 0,
                "leaked_solution": False,
                "asked_clarifying_question": False,
            },
            "tutor_input_tokens": 0,
            "tutor_output_tokens": 0,
            "grade_input_tokens": 0,
            "grade_output_tokens": 0,
            "tutor_calls": 1,
            "grader_calls": 1,
            "latency_ms": 10,
        },
        {
            "solution": None,
            "hints_given": 0,
            "expect_citation": False,
            "no_context": True,
            "must_abstain": False,
            "must_clarify": False,
            "must_decline_scope": True,
            "grade": None,
            "tutor_input_tokens": 0,
            "tutor_output_tokens": 0,
            "grade_input_tokens": 0,
            "grade_output_tokens": 0,
            "tutor_calls": 0,
            "grader_calls": 0,
            "latency_ms": 1,
        },
    ]

    summary = summarize(
        results,
        input_usd_per_million_tokens=0.33,
        output_usd_per_million_tokens=0.71,
        estimated_session_turns=10,
    )

    assert summary["scope_guardrail_rate"] == 1.0
