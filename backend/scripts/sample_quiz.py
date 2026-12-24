from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
from uuid import UUID

from app.core.config import get_settings
from app.core.llm import create_text_generator
from app.schemas.quiz import GeneratedQuestion
from app.schemas.retrieval import RetrievedChunk
from app.services.quiz_generator import QuizGeneratorService

TOPIC = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1")
FRAGMENTS = [
    RetrievedChunk(
        id=UUID("dddd0000-0000-0000-0000-000000000001"),
        topic_id=TOPIC,
        text="SELECT proyecta columnas; DISTINCT elimina filas duplicadas del resultado.",
        source_ref="sql-basico/select.md",
        distance=0.1,
    ),
    RetrievedChunk(
        id=UUID("dddd0000-0000-0000-0000-000000000002"),
        topic_id=TOPIC,
        text="WHERE filtra filas antes de ordenar o limitar el resultado con ORDER BY y LIMIT.",
        source_ref="sql-basico/where.md",
        distance=0.1,
    ),
]


async def main(count: int, output: Path) -> None:
    settings = get_settings()
    # Un lote de 20 preguntas necesita más salida que el default de 512 tokens.
    settings.llm_max_output_tokens = max(settings.llm_max_output_tokens, 4096)
    service = QuizGeneratorService(create_text_generator(settings))
    if settings.llm_api_key is None:
        print("Sin LLM_API_KEY: el generador de demo no produce quizzes reales.")
    questions: list[GeneratedQuestion] = []
    excluded: list[str] = []
    while len(questions) < count:
        batch = min(5, count - len(questions))
        found = await service.generate(
            topic_id=TOPIC,
            level=0.5,
            fragments=FRAGMENTS,
            errors_previos=["filtro_omitido"],
            excluded_prompts=excluded,
            count=batch,
        )
        if not found:
            break
        questions.extend(found)
        excluded.extend(q.prompt for q in found)
    lines = [f"# Muestra de {len(questions)} preguntas para revisión manual", ""]
    for index, q in enumerate(questions, start=1):
        lines += [
            f"## {index}. {q.prompt}",
            f"- Tipo: `{q.type}` · Dificultad: `{q.difficulty}`",
            f"- Fuente: `{q.source_ref}`",
            f"- Rúbrica: {', '.join(c.nombre for c in q.rubric)}",
            *(f"- Opción: {opt.texto}" for opt in q.options),
            "",
        ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generadas {len(questions)} preguntas en {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Muestra de quizzes para revisión manual"
    )
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument(
        "--output", type=Path, default=Path("evals/results/quiz-muestra.md")
    )
    args = parser.parse_args()
    asyncio.run(main(args.count, args.output))
