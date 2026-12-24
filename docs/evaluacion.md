# Rúbricas, preguntas e intentos (CAT-30)

Esquema de evaluación alineado con `docs/modelo-datos.dbml` y las decisiones
cerradas del equipo.

## Convenciones vs texto de la issue

La descripción original de CAT-30 hablaba de `user_id` y puntaje 0–1. Se aplican
las decisiones ya cerradas:

- **`student_id`** (D10: cada rol es su propia tabla).
- **`score` 0–10** en `attempts` (D14: `mastery.level = score / 10`).
- Se añade `topic_id` en `attempts` para el índice de historial
  `(student_id, topic_id, created_at DESC)`, y `error_type` para alimentar
  errores recurrentes (CAT-27).
- `reviewed_by` se guarda sin FK hasta que exista la tabla `teachers`.

## Tablas (`migrations/0004_evaluation_*`)

- `rubrics`: `criteria jsonb` con check de array; validado en Python por
  `validate_criteria` (`app/schemas/rubric.py`: `nombre`, `peso` > 0 y ≤ 1,
  `descripcion`).
- `questions`: `topic_id`, `rubric_id`, `type` (`multiple_choice` |
  `short_answer`), `prompt`, `difficulty` (`facil` | `media` | `dificil`).
- `attempts`: `student_id`, `topic_id`, `question_id`, `session_id`, `answer`,
  `score` 0–10, `feedback`, `rubric_result jsonb`, `error_type`, `status`,
  campos de revisión humana y `created_at`.

Índices: `ix_questions_topic_id`, `ix_questions_rubric_id`,
`ix_attempts_student_topic`, `ix_attempts_question_id`, `ix_attempts_session_id`.

## Seeds

`seeds/004_rubrics_questions.sql`: dos rúbricas y seis preguntas sintéticas de
SQL básico sobre los temas de `002_mastery_demo.sql`. Idempotente.

## Capas

```
app/db/models/{rubric,question,attempt}.py
app/schemas/rubric.py           validación de criterios
app/repositories/evaluation.py  consultas y escritura de intentos
```

## Coordinación con PR #7 (CAT-28)

El PR de CAT-28 crea una versión mínima de `attempts` en `0004_attempts_up.sql`.
Al mergear CAT-30, esa migración debe retirarse: esta tabla la reemplaza con
todos los campos del modelo y la misma columna `error_type`.

## Verificación

- Unitarios: esquema de criterios válidos e inválidos.
- Integración (requieren Postgres, se omiten en local): seeds, repositorios,
  check de puntaje 0–10, índice de historial y migración up/down reversible.