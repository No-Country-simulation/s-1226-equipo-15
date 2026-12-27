# CAT-45 · Evaluaciones finales, estudiante simulado y métricas

Paquete de trabajo acotado para ejecutar una evaluación reproducible del tutor y del evaluador.
Incluye un simulador sintético de estudiante de **3 sesiones**, cálculo de métricas y un contrato
de integración con el backend existente.

> **Estado:** paquete preparado para integración. No contiene resultados reales ni afirma que
> el tutor haya superado las evaluaciones. Para obtener métricas válidas hay que conectar un
> adaptador al tutor/evaluador reales y ejecutar con credenciales y configuración del proyecto.

## Contenido

- `cat45_evals/student_simulator.py`: perfiles y respuestas sintéticas para tres sesiones.
- `cat45_evals/metrics.py`: latencia p50/p95, tasa de éxito y estimación de costo.
- `cat45_evals/runner.py`: ejecutor que invoca un adaptador implementado por el proyecto.
- `cat45_evals/adapter.py`: contrato mínimo del adaptador.
- `tests/`: pruebas unitarias sin llamadas a proveedores externos.
- `results/`: destino de reportes generados.

## Ejecución

Desde esta carpeta:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Para ejecutar contra el sistema real, implementa un módulo Python que cumpla el contrato
`cat45_evals.adapter.EvaluationAdapter` y exponga `build_adapter()`. Luego:

```bash
python -m cat45_evals.runner --adapter mi_adaptador --output results
```

El adaptador debe devolver una medición por interacción, con latencia en milisegundos,
tokens de entrada/salida (si el proveedor los informa), estado de éxito y versión de prompt.
Si el proveedor no informa tokens o costo, el reporte lo deja como no disponible; no inventa
precios ni consumos.

## Métricas

- **Latencia p50/p95:** calculada sobre las interacciones completadas.
- **Tasa de éxito:** proporción de interacciones sin error.
- **Tokens:** suma de tokens reportados por el adaptador, cuando estén disponibles.
- **Costo:** suma de costos reportados por el adaptador, cuando estén disponibles.
- **Comparación de prompts:** agrupa métricas por `prompt_version`; se requiere ejecutar cada
  versión con el mismo conjunto de escenarios para una comparación justa.

Los estudiantes y respuestas de este paquete son completamente sintéticos. No usar datos reales.
