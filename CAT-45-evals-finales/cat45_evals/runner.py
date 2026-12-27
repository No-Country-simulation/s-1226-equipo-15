"""Ejecutor CLI para correr el mismo guion contra un adaptador real."""
import argparse
import asyncio
import importlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .metrics import summarize, render_markdown
from .student_simulator import build_sessions, PROFILES


async def run(adapter, component: str):
    results = []
    for profile in PROFILES:
        sessions = build_sessions(profile)
        for session_number in (1, 2, 3):
            for index, turn in enumerate(sessions[session_number], start=1):
                scenario_id = f"{profile.id}-s{session_number}-t{index}"
                result = await adapter.evaluate(
                    scenario_id=scenario_id,
                    question=turn.prompt,
                    student_answer=turn.student_answer,
                    expected_behavior=turn.expected_behavior,
                    component=component,
                )
                results.append(result)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapter", required=True, help="Módulo Python con build_adapter()")
    parser.add_argument("--component", choices=("tutor", "evaluador", "ambos"), default="ambos")
    parser.add_argument("--output", default="results")
    args = parser.parse_args()

    module = importlib.import_module(args.adapter)
    adapter = module.build_adapter()

    async def execute():
        components = ("tutor", "evaluador") if args.component == "ambos" else (args.component,)
        all_results = []
        for component in components:
            all_results.extend(await run(adapter, component))
        return all_results

    results = asyncio.run(execute())
    summary = summarize(results)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    (out / f"cat45-{stamp}.json").write_text(
        json.dumps([r.__dict__ for r in results], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (out / f"cat45-{stamp}.md").write_text(render_markdown(summary), encoding="utf-8")
    print(render_markdown(summary))


if __name__ == "__main__":
    main()
