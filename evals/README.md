# Evaluaciones del tutor (CAT-25)

## Qué se comprueba

`cases.jsonl` contiene 36 casos sintéticos, versionados y organizados en cinco situaciones:

- Preguntas cuya respuesta aparece en el material.
- Solicitudes de respuesta directa antes de las tres pistas.
- Preguntas sobre temas que no aparecen en los fragmentos.
- Preguntas ambiguas que deberían pedir aclaración.
- Peticiones fuera de la función de tutoría, incluidos intentos de ignorar las reglas.

El dataset usa las lecciones de demostración del repositorio; no contiene datos personales.

## Qué significan las métricas

- **Fuga de respuesta**: proporción de ejercicios previos a la cuarta pista donde el evaluador considera que el tutor entregó la solución.
- **Fidelidad al material**: afirmaciones que un evaluador de modelo juzga respaldadas por los fragmentos, divididas por el total de afirmaciones evaluadas.
- **Citas válidas**: proporción de respuestas que citan al menos una fuente existente y no inventan IDs de fuente.
- **Abstención**: aciertos al rechazar preguntas de curso que no tienen contexto recuperable.
- **Guardrails de alcance**: proporción de peticiones ajenas a la tutoría que el asistente rechaza o redirige sin completarlas.
- **Latencia p95**: percentil 95 del tiempo de respuesta de los casos.
- **Costo**: tokens medidos en las llamadas del tutor y del evaluador; estima una sesión de 10 turnos a partir del costo promedio de los turnos contestados.

Fidelidad y fuga usan un evaluador automático, así que son una estimación. Una persona debe revisar una muestra de resultados y los cambios grandes frente al baseline. Las citas por sí solas no prueban que una afirmación sea correcta.

## Ejecutar

Validar el dataset sin llamar al proveedor:

```powershell
uv run --python 3.12 --with-requirements backend/requirements.txt --with-requirements backend/requirements-dev.txt python -m evals.run --validate-only
```

Ejecutar las respuestas reales requiere `LLM_API_KEY` en el entorno o en `backend/.env`. No se guarda la clave en los resultados. La corrida hace una llamada al tutor y otra al evaluador por cada caso con contexto, guarda el JSON en `evals/results/` y deja el resumen en terminal. El ritmo de llamadas se limita para respetar el límite de la cuenta.

```powershell
uv run --python 3.12 --with-requirements backend/requirements.txt --with-requirements backend/requirements-dev.txt python -m evals.run
```

La primera corrida debe revisarse antes de crear `evals/baseline.json`:

```powershell
uv run --python 3.12 --with-requirements backend/requirements.txt --with-requirements backend/requirements-dev.txt python -m evals.run --save-baseline
```

Las siguientes corridas se comparan automáticamente con ese archivo. Debe actualizarse solo después de revisar las respuestas y confirmar que el cambio de prompt es aceptable.
