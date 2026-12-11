# Decisiones del proyecto

Registro único de decisiones para que nadie tenga que preguntar dos veces. Las decisiones abiertas se cierran en la tarea indicada.

| # | Decisión | Valor | Estado | Responsable / tarea |
| -- | -- | -- | -- | -- |
| D1 | Curso de referencia del MVP | **SQL básico** (sobre Python inicial: es concreto, fácil de corregir con rúbricas y alineado con Postgres) | ✅ Cerrada S1 | Equipo / CAT-17 |
| D2 | Front de la demo | Sin fijar:Next.js o Streamlit | ⏳ Abierta | Compañero de CAT-16 |
| D3 | Back | FastAPI (Python), lógica en servicios de dominio | ✅ Propuesta base | CAT-14 (Lazaro) |
| D4 | Base de datos | PostgreSQL + pgvector | ✅ Propuesta base | CAT-15 |
| D5 | Proveedor de LLM y embeddings | Sin fijar; se decide con el spike y evals | ⏳ Abierta | CAT-18 |
| D6 | Plataforma de despliegue | Propuesta: Railway (gestionada, compatible con Docker) | ⏳ Abierta | CAT-13 |
| D7 | Autenticación del MVP | Mínima: clave de API por institución + id de estudiante | ✅ Propuesta base | Pendiente confirmar con mentor |
| D8 | Estrategia de ramas | Trunk con ramas cortas, squash merge, `main` protegida | ✅ Cerrada | CAT-11 |
| D9 | Datum de datos | Solo datos sintéticos en desarrollo; secretos fuera del repo | ✅ Cerrada | Todo el equipo |

## Notas

* D2 queda explícitamente abierta: no se eligió front para no anticipar el trabajo asignado a CAT-16.
* D6 no implica despliegue realizado: CAT-13 prepara configuración, no ejecuta despliegue.
* Cuando se cierre una decisión abierta, actualizar esta tabla y el documento de arquitectura en el mismo PR.