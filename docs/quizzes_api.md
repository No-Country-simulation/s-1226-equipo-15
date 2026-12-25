# Endpoints de quizzes e intentos (CAT-33)

Flujo completo sobre `PrincipalDep` (CAT-39), reutilizando `QuizGeneratorService`
(CAT-31), `EvaluatorService` (CAT-32), `update_mastery` (CAT-27) y los
repositorios de CAT-30 sin lógica duplicada.

## Contrato

| Método | Ruta | Body | Respuesta |
| -- | -- | -- | -- |
| `POST` | `/quizzes` | `{topic_id, count}` (1–10) | 201 + preguntas con `id`, `prompt`, `type`, `options`, `difficulty`, `rubric_id`, `source_ref` |
| `POST` | `/attempts` | `{question_id, session_id, answer, idempotency_key?}` | 201 + `score` (0–10), `feedback`, `justificacion`, `error_type`, `mastery` |

`answer`: 1–4000 caracteres. `idempotency_key`: 8–100 caracteres, opcional.

## Reglas

- **Aislamiento**: el `student_id` sale de la clave; el tema, la pregunta y la
  sesión deben pertenecer a la institución y al estudiante autenticados (403).
- **Transacción única**: `attempts` + `mastery` se escriben y confirman juntos.
  `score = evaluation.score * 10` (D14) y `update_mastery` calcula el nivel.
- **Idempotencia**: `0005_attempt_idempotency_up.sql` agrega `idempotency_key`
  con índice único parcial `(student_id, idempotency_key)`; reenviar la misma
  clave devuelve el intento existente sin volver a sumar dominio.
- **RAG en demo**: `FakeEmbedder` sobre `content_chunks` (ver CAT-18).

## Capas

```
routes/quizzes.py        HTTP + OpenAPI
controllers/quiz_flow.py mapeo a respuestas
services/quiz_flow.py    orquestación (sin FastAPI)
repositories/{topics,evaluation,mastery,content}.py
```

## Verificación

Tests unitarios de validación de entrada e integración (requieren Postgres, se
omiten en local): flujo quiz→intento→dominio, idempotencia, aislamiento,
OpenAPI y migración reversible.