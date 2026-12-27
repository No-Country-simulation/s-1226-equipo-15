"""Agregación de métricas observadas, sin asumir precios del proveedor."""
from collections import defaultdict
from math import ceil
from typing import Iterable
from .adapter import InteractionResult


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    if not 0 <= p <= 100:
        raise ValueError("p debe estar entre 0 y 100")
    ordered = sorted(values)
    # Percentil nearest-rank: simple y reproducible.
    return ordered[max(0, ceil((p / 100) * len(ordered)) - 1)]


def summarize(results: Iterable[InteractionResult]) -> dict:
    groups = defaultdict(list)
    for result in results:
        groups[(result.component, result.prompt_version)].append(result)

    report = []
    for (component, version), rows in sorted(groups.items()):
        latencies = [r.latency_ms for r in rows if r.success]
        known_costs = [r.cost_usd for r in rows if r.cost_usd is not None]
        known_input = [r.input_tokens for r in rows if r.input_tokens is not None]
        known_output = [r.output_tokens for r in rows if r.output_tokens is not None]
        report.append({
            "component": component,
            "prompt_version": version,
            "total": len(rows),
            "successes": sum(r.success for r in rows),
            "success_rate": sum(r.success for r in rows) / len(rows),
            "latency_p50_ms": percentile(latencies, 50),
            "latency_p95_ms": percentile(latencies, 95),
            "input_tokens": sum(known_input) if known_input else None,
            "output_tokens": sum(known_output) if known_output else None,
            "cost_usd": round(sum(known_costs), 8) if known_costs else None,
            "cost_observations": len(known_costs),
        })
    return {"groups": report, "observations": sum(len(v) for v in groups.values())}


def render_markdown(summary: dict) -> str:
    lines = [
        "# Reporte de evaluaciones CAT-45", "",
        f"- Interacciones registradas: {summary['observations']}",
        "- Datos sintéticos; completar con una ejecución real del adaptador.",
        "", "| Componente | Prompt | Éxitos | Tasa éxito | p50 (ms) | p95 (ms) | Tokens entrada | Tokens salida | Costo USD |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for g in summary["groups"]:
        fmt = lambda x: "N/D" if x is None else str(x)
        lines.append(
            f"| {g['component']} | {g['prompt_version']} | "
            f"{g['successes']}/{g['total']} | {g['success_rate']:.1%} | "
            f"{fmt(g['latency_p50_ms'])} | {fmt(g['latency_p95_ms'])} | "
            f"{fmt(g['input_tokens'])} | {fmt(g['output_tokens'])} | "
            f"{fmt(g['cost_usd'])} |"
        )
    lines += ["", "## Notas", "",
              "- N/D significa que el adaptador no proporcionó ese dato.",
              "- Comparar prompts solo con el mismo conjunto de escenarios.",
              "- No hay umbrales de aprobación definidos en este paquete."]
    return "\n".join(lines) + "\n"
