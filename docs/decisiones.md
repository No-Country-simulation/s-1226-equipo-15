# Decisiones del proyecto

Registro único de decisiones para que nadie tenga que preguntar dos veces. Las decisiones abiertas se cierran en la tarea indicada.

| # | Decisión | Valor | Estado | Responsable / tarea |
| -- | -- | -- | -- | -- |
| D1 | Curso de referencia del MVP | **SQL básico** (sobre Python inicial: es concreto, fácil de corregir con rúbricas y alineado con Postgres) | ✅ Cerrada S1 | Equipo / CAT-17 |
| D2 | Front de la demo | **Next.js (App Router), TypeScript, Tailwind CSS v4 y shadcn/ui** (sin modo oscuro) | ✅ Cerrada | CAT-16 |
| D3 | Back | FastAPI (Python), lógica en servicios de dominio | ✅ Propuesta base | CAT-14 (Lazaro) |
| D4 | Base de datos | PostgreSQL + pgvector | ✅ Propuesta base | CAT-15 |
| D5 | Proveedor de LLM y embeddings | Chat: Groq Free con `openai/gpt-oss-120b` (OpenAI-compatible, 10 rpm / 100 rpd) + fallback enlatado. RAG en demo con FakeEmbedder/keyword; embeddings definitivos fuera del alcance de la simulación | ✅ Cerrada para demo | CAT-18 |
| D6 | Plataforma de despliegue | Propuesta: Railway (gestionada, compatible con Docker) | ⏳ Abierta | CAT-13 |
| D7 | Autenticación del MVP | Mínima: clave de API por institución + id de estudiante | ✅ Propuesta base | Pendiente confirmar con mentor |
| D8 | Estrategia de ramas | Trunk con ramas cortas, squash merge, `main` protegida | ✅ Cerrada | CAT-11 |
| D9 | Datum de datos | Solo datos sintéticos en desarrollo; secretos fuera del repo | ✅ Cerrada | Todo el equipo |
| D10 | Separación de roles | `students` y `teachers` son tablas propias; se elimina `users.role` | ✅ Cerrada S1 | Equipo |
| D11 | Grupo escolar | Entidad `groups` + FK en `students` (ni varchar libre ni `courses`) | ✅ Cerrada S1 | Equipo |
| D12 | Alta de estudiante | Se persisten `initial_goal` y `consent_given_at` del formulario | ✅ Cerrada S1 | Equipo |
| D13 | Notas del docente | Tabla `teacher_notes` (estudiante, docente, texto, fecha) | ✅ Cerrada S1 | Equipo |
| D14 | Escala de calificación | `attempts.score` en 0–10; `mastery.level = score / 10` (0–1) | ✅ Cerrada S1 | Equipo |
| D15 | Contenido del diseño | Figma es ilustrativo; se mantiene D1 (SQL básico) como curso de referencia | ✅ Cerrada S1 | Equipo |
| D16 | Ingesta de material | Entidad `resources` + `content_chunks.resource_id`; ciclo uploaded→ready; PDF/DOCX/PPTX hasta 25 MB | ✅ Cerrada S1 | Equipo |
| D17 | Cierre de sesión | `status` + `end_reason` + `last_activity_at`; cierre explícito, por inactividad o por límite | ✅ Cerrada S1 | Equipo |
| D18 | Trazabilidad de IA | `ai_runs` y revisión humana de `attempts` para medir fidelidad, fuga, latencia, costo y acuerdo | ✅ Cerrada S1 | Equipo |

## Notas

* D2 cerrada en CAT-16: se eligió **Next.js (App Router), TypeScript, Tailwind CSS v4 y shadcn/ui** por tipado estricto de punta a punta, alineación con CI (`frontend/` con `lint`, `typecheck`, `test`, `build`), soporte nativo en Vercel y mapeo directo de tokens de Figma (`IA-LEARNING-MENTOR-DS`). Se descartó **Streamlit** por menor flexibilidad para landing multi-sección, layouts diferenciados por rol y sistema de diseño propio.
* D6 no implica despliegue realizado: CAT-13 prepara configuración, no ejecuta despliegue.
* Cuando se cierre una decisión abierta, actualizar esta tabla y el documento de arquitectura en el mismo PR.