# Planificador de siguiente paso (CAT-37)

Reglas **deterministas** que ordenan los siguientes pasos de estudio a partir de
un perfil de dominio, con motivos legibles. Sin FastAPI ni DB: lo reutilizan
CAT-38 (endpoints) y CAT-42 (MCP).

## Entrada y salida

`StudentProfile(student_id, topics, now)` donde cada `TopicProfile` tiene `id`,
`title`, `level` (0–1), `attempts_count`, `last_practiced_at`,
`prerequisite_ids` y `recurrent_errors`.

Devuelve `list[PlanStep]` ordenado por prioridad con `action` ∈
`repasar | reforzar | avanzar | hacer_quiz`, `reason` y `priority`.

## Reglas explícitas

| Condición | Acción | Prioridad |
| -- | -- | -- |
| Prerrequisitos con dominio `< 0.7` | se excluye el tema | — |
| `level < 0.6` con intentos previos, o errores recurrentes | `reforzar` | `2 + (1-level) + 0.3 * n_errores` |
| Sin práctica en ≥ 7 días | `repasar` | `1.2 + (1-level)` |
| `level >= 0.8` y sin errores | `hacer_quiz` | `0.8 + días/100` |
| Otros casos | `avanzar` | `1.0 + (1-level)` |

Los motivos incluyen el porcentaje de dominio y los errores recurrentes, por
ejemplo: *"Tu dominio en JOINs es 40% y se repite join_sin_condicion."*

## IA opcional

`rewrite_reasons(steps)` usa un `TextGenerator` inyectado solo para
reescribir el **texto** del motivo (`planner_reason` v1 implícito en el prompt).
Nunca cambia acciones, prioridades ni orden; si la salida no es válida o el
proveedor falla, conserva el motivo determinista.

## Tests

Perfiles sintéticos: estudiante nuevo, avanzado, estancado con error recurrente,
repaso espaciado, bloqueo por prerrequisitos, reescritura con fallback y
simulación de 6 semanas.