# Generador de quizzes (CAT-31)

Genera preguntas con rúbrica a partir de fragmentos reales del material,
usando el `TextGenerator` de CAT-18 y el esquema `Criterion` de CAT-30.

## Contrato

```python
service = QuizGeneratorService(create_text_generator(settings))
questions = await service.generate(
    topic_id=topic_id,
    level=0.5,                 # dominio 0–1 (D14)
    fragments=chunks,          # RetrievedChunk con source_ref
    errors_previos=["filtro_omitido"],
    excluded_prompts=["¿Qué cláusula filtra filas?"],
    count=3,
)
```

- Tipos: `multiple_choice` (2–4 opciones, sin respuesta correcta expuesta) y
  `short_answer` (sin opciones).
- Dificultad según dominio: `< 0.4` → `facil`, `< 0.75` → `media`, `>= 0.75` →
  `dificil`; se permite la dificultad adyacente.
- Fidelidad: `source_ref` debe pertenecer a los fragmentos recibidos y todos
  los fragmentos deben ser del `topic_id` solicitado.
- No repite `excluded_prompts` ni preguntas dentro del mismo lote.
- Salida JSON validada con Pydantic (`QuizPayload`) y reintento hasta 2 veces;
  si falla, devuelve `[]` (nunca inventa preguntas).

## Prompt versionado

`app/ai/prompts/generador_v1.md`. Cambios de comportamiento → nueva versión y
actualización de `GENERATOR_PROMPT_VERSION`.

## Muestra de 20 preguntas

```bash
cd backend
python -m scripts.sample_quiz --count 20
```

Escribe `evals/results/quiz-muestra.md` para revisión manual. Sin `LLM_API_KEY`
el generador de demo devuelve 0 preguntas y lo avisa.

## Capas

```
app/ai/prompts/generador_v1.md  prompt versionado
app/schemas/quiz.py             esquema de salida
app/services/quiz_generator.py  lógica pura (reutilizable por API y MCP)
```

## Verificación

Tests con LLM simulado: generación válida, reintento, filtros de fidelidad y
exclusión, mapeo de dificultad, entradas inválidas, fallback y prompt versionado.