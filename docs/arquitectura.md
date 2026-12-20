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

## 2. Modelo de datos (19 tablas)

> Fuente de verdad: `docs/modelo-datos.dbml`. Validado contra el design system
> de Figma (páginas *Dashboard de maestros* y *Experiencia del estudiante*).
> Los textos del diseño (Ciencias, 2º A) son ilustrativos: el curso de
> referencia sigue siendo SQL básico (D1, D15).

| Tabla | Campos principales |
| -- | -- |
| `institutions` | id, name |
| `institution_api_keys` | id, institution_id, key_prefix, key_hash, active (D7) |
| `groups` | id, institution_id, name — "2º A" (D11) |
| `students` | id, institution_id, group_id, student_code, name, email, initial_goal, consent_given_at |
| `teachers` | id, institution_id, name, email, title, department, bio |
| `teacher_notes` | id, student_id, teacher_id, body, created_at (D13) |
| `resources` | id, institution_id, teacher_id, topic_id, group_id, file_*, status, visible_to_students (D16) |
| `courses` | id, institution_id, teacher_id, title, description |
| `enrollments` | student_id, course_id |
| `topics` | id, course_id, parent_topic_id, title, objective, position |
| `content_chunks` | id, topic_id, resource_id, text, embedding, source_ref |
| `sessions` | id, student_id, course_id, topic_id, started_at, ended_at, status, end_reason, last_activity_at (D17) |
| `messages` | id, session_id, role, content, created_at |
| `rubrics` | id, criteria (JSON) |
| `questions` | id, topic_id, rubric_id, type, prompt, difficulty |
| `attempts` | id, student_id, question_id, session_id, answer, score (0–10), feedback, rubric_result (JSON), status, reviewed_by/score/at, created_at (D18) |
| `mastery` | student_id, topic_id, level (0–1 = score/10), attempts_count, updated_at |
| `study_plan_items` | id, student_id, topic_id, reason, status, position, due_date, created_at |
| `ai_runs` | id, session_id, message_id, attempt_id, kind, model, prompt_version, tokens, latency, cost, citations (D18) |

### Cardinalidades

| Relación | Tipo |
| -- | -- |
| Institución → Grupos / Estudiantes / Docentes / Cursos / Claves API | 1 a N |
| Grupo → Estudiantes | 1 a N |
| Docente → Cursos / Notas | 1 a N |
| Estudiante ↔ Cursos (`enrollments`) | N a M |
| Curso → Temas | 1 a N |
| Tema → Subtemas (unidades → temas) | 1 a N (auto-relación) |
| Tema → Fragmentos / Preguntas | 1 a N |
| Pregunta → Rúbrica | N a 1 |
| Estudiante → Notas / Sesiones / Intentos / Plan | 1 a N |
| Sesión → Mensajes | 1 a N |
| Estudiante ↔ Tema (`mastery`) | N a M, clave compuesta |

### Reglas de integridad

- La api key identifica la institución; todo dato de estudiante se filtra por
  `institution_id` **y** se verifica que el `student_id` de la request pertenezca
  a esa institución (D7). Nunca guardar la clave en claro.
- `email` y `student_code` son únicos **por institución**, no globales.
- `mastery` se actualiza solo desde el servicio de evaluación, con
  `level = score / 10` (D14).
- `attempts` guarda siempre la justificación del puntaje (`rubric_result`).
- Derivados, no columnas: promedio, nivel (Bueno ≥ 8 / Medio 6–7.9 / Bajo < 6),
  distribución de niveles, estudiantes activos, última revisión y racha.
- Ingesta (D16): el archivo vive en object storage y `resources` registra su
  estado; el tutor solo recupera chunks de recursos en `ready` y visibles para
  el estudiante. Límite de Figma: 25 MB, PDF/DOCX/presentación.
- Cierre de sesión (D17): `active → ended | expired`, con `end_reason`. Una
  sola sesión activa por (estudiante, curso, tema); `mastery` se actualiza al
  cerrar con al menos un intento.
- Trazabilidad (D18): cada llamada al modelo deja un `ai_runs` con versión del
  prompt, chunks recuperados/citados, tokens, latencia, costo y banderas de
  guardrail. Las correcciones pueden ser revisadas por un docente.
- Asistencia y entidad de evaluación (nota/fecha/estado por examen): pendientes
  de la siguiente pasada del modelo.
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

### Límites y evidencia

- El tutor responde solo desde chunks de `resources` en `ready` y visibles
  para el estudiante; si no hay chunks relevantes, declara que no tiene
  material (objetivos: fuga ≤ 5 %, fidelidad ≥ 90 %).
- Cada llamada al modelo registra `ai_runs` (versión del prompt, modelo,
  tokens, latencia, costo, chunks recuperados y citados) para comparar evals
  entre versiones.
- El evaluador usa `rubrics.criteria`; cada corrección queda en
  `attempts.rubric_result` y puede ser revisada por un docente
  (`status`, `reviewed_*`) para medir el acuerdo ≥ 80 % con corrección humana.
- Metas de producto: latencia p95 del tutor ≤ 5 s y costo por sesión
  registrado. El proveedor de LLM/embeddings (D5) sigue abierta.