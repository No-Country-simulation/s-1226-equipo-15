# Perfil y temario (CAT-28)

Servicio de perfil separado del controlador y reutilizable por MCP, sobre la
tabla `mastery` (CAT-26) y la lógica de errores recurrentes (CAT-27).

## Endpoints

| Método | Ruta | Respuesta |
| -- | -- | -- |
| `GET` | `/api/students/{student_id}/profile` | dominio por tema, errores recurrentes y última actividad |
| `GET` | `/api/courses/{course_id}/topics` | temario ordenado por `position`, con `parent_topic_id`, paginado |

El perfil incluye `title` por tema, `level` (0–1), `attempts_count`, un mapa
`recurrent_errors` por tema y `last_activity_at` (de `sessions`).

Paginación: `limit` (por defecto 20, máximo 100) y `offset`. Fuera de rango →
422 con el formato de error estándar.

## Aislamiento

- `/students/{id}/profile`: el `id` debe coincidir con el `student_id` resuelto
  por la clave; si no, 403. Lo valida `ProfileService`, no el controlador.
- `/courses/{id}/topics`: el curso debe pertenecer a la institución de la clave;
  si no, 403. No se usa `enrollments` (no existe todavía).

## Tabla `attempts` (migración `0004`)

Mínima para alimentar los errores recurrentes: `student_id`, `topic_id`,
`session_id`, `answer`, `score` (0–10), `error_type`, `created_at`, con índice
por `(student_id, topic_id)`. `seeds/003_attempts_demo.sql` carga intentos
sintéticos con un error repetido dos veces.

## Capas

```
routes/profile.py         HTTP y OpenAPI
controllers/profile.py    mapeo a respuestas
services/profile.py       reglas de perfil y autorización (sin FastAPI)
repositories/             mastery, attempts, sessions, courses, topics
```

## Verificación

- Unitarios: aislamiento de perfil, ensamblado, autorización del curso y
  paginación.
- Integración (requieren Postgres, se omiten en local): perfil con filas
  reales, orden y paginación del temario, OpenAPI y migración `up`/`down`.
- Local: 43 passed, 16 skipped; en CI corren con la imagen pgvector.

## Nota sobre la rama

Esta rama se apila sobre `joseM/cat-27-logica-dominio` porque CAT-27 aún no
estaba mergeada. El PR apunta a esa rama; GitHub lo redirige a `main`
automáticamente cuando CAT-27 se mergea.