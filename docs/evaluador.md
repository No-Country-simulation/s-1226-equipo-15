# Agente evaluador (CAT-32)

Corrección de respuestas con rúbrica y salida JSON explicable, construido sobre
el `TextGenerator` de CAT-18 y el esquema `Criterion` de CAT-30.

## Contrato

```python
service = EvaluatorService(create_text_generator(settings))
result = await service.evaluate(
    question="¿Qué cláusula filtra filas?",
    criteria=[{"nombre": "exactitud", "peso": 0.6, "descripcion": "..."}],
    answer="WHERE",
)
# EvaluationResult(score=0.8, feedback=..., justificacion=[...], error_type=...)
```

- `score` y `puntaje` por criterio: **0–1** (D14: la nota de Figma 0–10 es `score * 10`).
- `justificacion`: un objeto por cada criterio de la rúbrica, con el mismo `nombre`.
- `feedback`: orienta qué falta o qué reforzar, **sin revelar la solución**.
- `error_type`: identificador corto del error detectado (alimenta errores
  recurrentes de CAT-27), o `null`.

## Prompt versionado

`app/ai/prompts/evaluador_v1.md`, cargado por `load_evaluator_prompt()`.
Cualquier cambio de comportamiento se hace en un archivo `evaluador_v2.md` y se
actualiza `EVALUATOR_PROMPT_VERSION`, dejando evals comparables.

## Validación, reintento y fallback seguro

1. Se pide JSON al modelo (`response_format={"type": "json_object"}`).
2. `parse_json_response` limpia cercos Markdown y valida contra
   `EvaluationResult` (Pydantic).
3. Se rechazan salidas con nombres de criterios distintos a la rúbrica o con
   frases que filtran la solución; se reintenta hasta `max_retries` (2) con un
   recordatorio estricto en el prompt.
4. Si el proveedor falla o agota los reintentos: `score = 0.0`,
   `error_type = "evaluacion_no_disponible"` y mensaje pidiendo reintento o
   revisión docente. Nunca se inventa un puntaje.

La consistencia se apoya en `LLM_TEMPERATURE=0` (CAT-18) y se verifica repitiendo
la misma respuesta 5 veces con LLM simulado.

## Capas

```
app/ai/prompts/evaluador_v1.md    prompt versionado
app/schemas/evaluator.py          esquema de salida
app/services/evaluator.py         lógica pura, sin FastAPI ni DB (reutilizable por MCP)
```

## Verificación

Tests con `StubGenerator`: validación, reintento por JSON inválido, criterios
incorrectos o fuga de solución, fallback seguro, consistencia en 5 repeticiones y
rechazo de rúbrica vacía.