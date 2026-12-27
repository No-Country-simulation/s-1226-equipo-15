import pytest
from cat45_evals.adapter import InteractionResult
from cat45_evals.metrics import percentile, summarize, render_markdown


def test_percentile_nearest_rank():
    assert percentile([10, 20, 30, 40], 95) == 40
    assert percentile([], 95) is None


def test_metrics_group_by_component_and_prompt():
    rows = [
        InteractionResult("a", "tutor", "v1", 100, True, 10, 5, 0.01),
        InteractionResult("b", "tutor", "v1", 200, False),
        InteractionResult("c", "evaluador", "v2", 50, True),
    ]
    result = summarize(rows)
    assert result["observations"] == 3
    tutor = next(x for x in result["groups"] if x["component"] == "tutor")
    assert tutor["success_rate"] == pytest.approx(0.5)
    assert tutor["latency_p95_ms"] == 100
    assert tutor["cost_usd"] == 0.01
    assert "Reporte de evaluaciones CAT-45" in render_markdown(result)
