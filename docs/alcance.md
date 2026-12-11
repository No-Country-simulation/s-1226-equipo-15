# Alcance y preguntas al mentor (CAT-19)

El brief de la simulación es genérico. Estas son las respuestas provisionales del equipo para destrabar S1; quedan **pendientes de confirmación del mentor**.

| Pregunta | Respuesta provisional |
| -- | -- |
| 1. ¿Usuario objetivo: estudiante, docente o ambos? | **Estudiantes** como usuario principal; docentes como consumidores secundarios del progreso. |
| 2. ¿Hay curso de referencia? | No lo impone el cliente: elegimos **SQL básico** (decisión D1). |
| 3. ¿API integrable, app completa o ambas? | **Ambas, con API primero**: contrato REST estable y una demo web encima. El front se decide en CAT-16. |
| 4. ¿Criterios específicos de evaluación? | Los del enunciado de la simulación + métricas de `docs/process/uso-responsable-de-ia.md`. Confirmar con el mentor. |
| 5. ¿Stack obligatorio? | No. Propuesta: FastAPI + Postgres/pgvector; front abierto. |

## Entregable de F0

Base técnica y de alcance para trabajar sin fricción el resto de las semanas:

- Repositorio con `main` protegida, plantilla de PR y README.
- Documentos de arquitectura, decisiones, alcance y flujo de trabajo.
- Convenciones de ramas, commits y definición de terminado.

## Fuera de alcance de esta rama base

Las implementaciones de CAT-12 a CAT-18 pertenecen a las tareas asignadas (back, front, DB, CI, staging, curso, spike de IA). Esta rama solo prepara el terreno para que cada persona trabaje la suya.