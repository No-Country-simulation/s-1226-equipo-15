# Endpoints de progreso y siguiente paso (CAT-38)

- `GET /students/{student_id}/next-step`: pasos ordenados con motivo, calculados
  por `PlannerService` (CAT-37).
- `GET /students/{student_id}/progress`: dominio por tema, evolución semanal,
  historial de intentos, temas más débiles y siguientes pasos.

## Aislamiento y reutilización

`student_id` debe coincidir con el `Principal` resuelto por la clave (403 en
caso contrario). Toda la lógica vive en `ProgressService` sin FastAPI, de modo
que el servidor MCP (CAT-42) puede llamarlo directamente; el controlador solo
mapea respuestas.

## Datos y derivados

- Dominio: `mastery` unida a `topics` (título y posición).
- Errores recurrentes: `detectar_errores_recurrentes` (CAT-27) sobre
  `attempts.error_type`.
- Dependencias para el planificador: `topics.parent_topic_id`.
- Evolución semanal: `date_trunc('week', created_at)` sobre `attempts` (4 semanas).
- Temas más débiles: los 3 de menor `level`.

## Verificación

Tests unitarios (aislamiento, agregados) e integración con Postgres (flujo
completo, latencia < 500 ms, OpenAPI y 403 entre estudiantes).