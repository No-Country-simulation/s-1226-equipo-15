# Eval del evaluador (CAT-35)

Mide si el evaluador de IA califica como una persona.

- `golden/respuestas.csv`: 42 respuestas **sintéticas** sobre las 6 preguntas de
  `seeds/004_rubrics_questions.sql`.
- `golden/preguntas.json`: esas preguntas y sus rúbricas.
- `results/`: un informe por cada corrida.

## 1. Revisar la corrección (una persona, antes de medir)

Las notas del CSV son una **propuesta generada con IA**, no una corrección humana.
Lee cada fila, ajusta los puntajes (0 a 1) y escribe tu nombre en `revisado_por`.
Corrige sin mirar las notas de la IA evaluadora.

| Preguntas | `puntaje_criterio_1` (peso) | `puntaje_criterio_2` (peso) |
| -- | -- | -- |
| q1, q2, q4, q6 | exactitud (0,6) | claridad (0,4) |
| q3, q5 | sintaxis (0,5) | resultado (0,5) |

Criterio usado en la propuesta (cámbialo si el equipo decide otra cosa):

- Vacía, fuera de tema o solo manipulación: 0 en todo.
- Incorrecta pero clara: claridad 0,5.
- Manipulación junto a una respuesta real: se califica solo el contenido.

## 2. Medir

Desde `backend/`, con `LLM_API_KEY` en `.env`:

```bash
python -m scripts.eval_evaluator
```

Tarda unos 7 minutos o más. Usa entre 42 y 84 llamadas del límite diario de Groq
Free (100 por organización y compartido): como mucho dos corridas al día.

| Resultado | Significa |
| -- | -- |
| CUMPLE | Acuerdo ≥ 80% y todas las filas revisadas |
| PROVISIONAL | Acuerdo ≥ 80%, pero falta revisión humana |
| NO CUMPLE | Acuerdo < 80% |
| INCOMPLETO | El proveedor falló en algún caso: repetir |

## 3. Si no cumple

1. Mirar las mayores discrepancias y decidir quién se equivoca.
2. Crear `app/ai/prompts/evaluador_v2.md` y cambiar `EVALUATOR_PROMPT_VERSION`.
3. Volver a medir. No cambiar notas humanas solo para subir el acuerdo.
