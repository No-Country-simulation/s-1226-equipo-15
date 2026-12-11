# Uso responsable de IA y métricas

La IA acelera el desarrollo, pero **las personas del equipo son responsables de todo lo que se mergea**.

## Reglas

1. Nada se mergea sin revisión humana, incluido el código generado por IA.
2. Sin secretos en prompts: claves, tokens y credenciales van siempre en variables de entorno; `.env` fuera del repo.
3. Sin datos personales reales de estudiantes: en desarrollo solo datos sintéticos.
4. Dependencias verificadas antes de agregarlas (existencia, mantenimiento y licencia).
5. Todo cambio de comportamiento lleva un test que falla sin el cambio.
6. Declarar el uso de IA en el PR (sí / no / parcial) y el resultado de evals si aplica.
7. Si no entendemos el código generado, no se mergea.
8. Los prompts de producto son código: viven en el repo, versionados, con evals asociados.

## Métricas de proceso (revisión semanal viernes)

| Métrica | Objetivo inicial |
| -- | -- |
| Lead time por feature | ≤ 3 días |
| Tiempo de ciclo de PR | ≤ 24 h |
| CI en verde al primer intento | ≥ 70% |
| Cobertura del código nuevo | ≥ 70% |
| Retrabajo | ≤ 15% |

## Métricas del producto

| Métrica | Objetivo inicial |
| -- | -- |
| Acuerdo evaluador vs corrección humana (40+ respuestas) | ≥ 80% |
| Fuga de respuesta del tutor | ≤ 5% |
| Fidelidad al material | ≥ 90% |
| Latencia p95 del tutor | ≤ 5 s |
| Costo por sesión | Registrar |

Los resultados de evals se guardan en `evals/results/` para comparar entre versiones.