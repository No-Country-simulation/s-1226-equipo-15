# Arquitectura y modelo de datos

> Base acordada para S1. El stack es una propuesta; las decisiones pendientes están en `docs/decisiones.md`.

## 1. Arquitectura

```
Cliente web (demo)  ─┐
Plataformas externas ─┼─► API REST ─┐
Clientes de IA (MCP) ─► Servidor MCP ┴─► Servicios de dominio ─► Postgres + pgvector
                                          ├─ Agente tutor (RAG)
                                          ├─ Agente evaluador (rúbricas)
                                          └─ Planificador
```

**Regla clave:** la lógica vive en los servicios de dominio. La API REST y el servidor MCP son capas finas que los llaman.

### Stack propuesto

| Capa | Propuesta | Estado |
| -- | -- | -- |
| Front | Next.js o Streamlit para la demo | **Abierto** — lo decide el compañero de CAT-16 |
| Back | FastAPI (Python) | Propuesto — CAT-14 (Lazaro) |
| DB | PostgreSQL con pgvector | Propuesto — CAT-15 |
| IA | API de LLM con salidas estructuradas + embeddings para RAG | CAT-18 |
| MCP | SDK oficial de Python (FastMCP) | Fase posterior |
| CI/CD | GitHub Actions + plataforma gestionada | CAT-12 / CAT-13 |

## 2. Modelo de datos (13 tablas)

| Tabla | Campos principales |
| -- | -- |
| `institutions` | id, name |
| `users` | id, institution_id, role (student/teacher), name, email |
| `courses` | id, institution_id, title, description |
| `enrollments` | user_id, course_id |
| `topics` | id, course_id, parent_topic_id, title, position |
| `content_chunks` | id, topic_id, text, embedding, source_ref |
| `sessions` | id, user_id, course_id, started_at, ended_at |
| `messages` | id, session_id, role, content, created_at |
| `rubrics` | id, criteria (JSON) |
| `questions` | id, topic_id, rubric_id, type, prompt, difficulty |
| `attempts` | id, user_id, question_id, session_id, answer, score, feedback, rubric_result (JSON), created_at |
| `mastery` | user_id, topic_id, level (0–1), attempts_count, updated_at |
| `study_plan_items` | id, user_id, topic_id, reason, status, created_at |

### Cardinalidades

| Relación | Tipo |
| -- | -- |
| Institución → Usuarios / Cursos | 1 a N |
| Usuarios ↔ Cursos (`enrollments`) | N a M |
| Curso → Temas | 1 a N |
| Tema → Subtemas | 1 a N (auto-relación) |
| Tema → Fragmentos / Preguntas | 1 a N |
| Pregunta → Rúbrica | N a 1 |
| Usuario → Sesiones / Intentos / Plan | 1 a N |
| Sesión → Mensajes | 1 a N |
| Usuario ↔ Tema (`mastery`) | N a M, clave compuesta |

### Reglas de integridad

- Todo dato de estudiante se filtra por `user_id` en el servidor.
- `mastery` se actualiza solo desde el servicio de evaluación.
- `attempts` guarda siempre la justificación del puntaje (`rubric_result`).
- Migraciones versionadas y reversibles. Datos de desarrollo: solo sintéticos.

## 3. API REST (contrato inicial)

| Método y ruta | Descripción | Herramienta MCP |
| -- | -- | -- |
| `POST /sessions` | Inicia sesión de estudio | |
| `POST /sessions/{id}/messages` | Envía mensaje al tutor | |
| `GET /students/{id}/profile` | Dominio por tema y errores recurrentes | `get_student_profile` |
| `POST /quizzes` | Genera preguntas adaptadas | `generate_quiz` |
| `POST /attempts` | Corrige una respuesta con rúbrica | `grade_answer` |
| `GET /students/{id}/progress` | Resumen de avance | `get_progress` |
| `GET /students/{id}/next-step` | Siguiente paso recomendado | `recommend_next_step` |
| `GET /courses/{id}/topics` | Temario | Resource MCP |

## 4. Módulos de IA

| Módulo | Entrada | Salida |
| -- | -- | -- |
| Tutor | Mensaje, perfil, fragmentos recuperados | Respuesta con pistas y citas al material |
| Generador de quizzes | Tema, nivel, errores previos | Preguntas con rúbrica |
| Evaluador | Pregunta, rúbrica, respuesta | Puntaje, feedback, justificación (JSON) |
| Planificador | Perfil de dominio | Lista ordenada de siguientes pasos |