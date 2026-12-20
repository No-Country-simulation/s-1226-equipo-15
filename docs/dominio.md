# Actualización de dominio y errores recurrentes (CAT-27)

Lógica pura y determinista en `app/services/mastery.py`. Sin base de datos,
sin FastAPI y sin proveedor de IA: la reutilizan la API y el futuro servidor MCP.

## `update_mastery(nivel_actual, puntaje, dificultad, intentos, config)`

- `nivel_actual`: dominio previo en 0–1 (D14).
- `puntaje`: nota de la respuesta en 0–10; se normaliza a 0–1 internamente.
- `dificultad`: `facil` | `media` | `dificil`.
- `intentos`: número de intentos **previos**; con 0 el nivel queda igual al puntaje.
- `config`: `MasteryConfig`, todos los parámetros ajustables.

### Fórmula

Es un promedio ponderado con inercia acotada:

```text
peso_previo = min(intentos, historial_max) * inercia
peso_nuevo  = pesos[dificultad]
nivel_nuevo = (nivel_actual * peso_previo + puntaje/10 * peso_nuevo)
              / (peso_previo + peso_nuevo)
```

Se limita a 0–1 y se redondea con `ROUND_HALF_UP` a `precision` decimales.

| Parámetro | Valor | Sentido |
| -- | -- | -- |
| `historial_max` | 5 | Tope de intentos pasados que cuentan: los más recientes pesan más |
| `inercia` | 0.6 | Reduce el peso del historial frente al intento nuevo |
| `pesos.facil` | 0.8 | Aciertos fáciles suman menos |
| `pesos.media` | 1.0 | Referencia |
| `pesos.dificil` | 1.2 | Los intentos difíciles mueven más el dominio |
| `precision` | 4 | Coincide con `numeric(5,4)` de la tabla `mastery` |

Ejemplo: primer intento con 8.6 en dificultad media → `0.8600`. Con nivel
0.5 y diez intentos previos, un 10 difícil sube más que un 10 fácil.

### Casos límite

Primer intento, racha de aciertos, racha de fallos, nivel 0 y 1,
entradas fuera de rango y dificultad desconocida (todos testeados).

## Errores recurrentes

`detectar_errores_recurrentes(intentos, min_ocurrencias=2)` recibe
`ErrorIntento(topic_id, tipo)` y devuelve, por tema, los tipos de error que
aparecen al menos dos veces. `min_ocurrencias` debe ser ≥ 2.

## Simulación

`test_simulacion_estudiante_virtual` recorre puntajes crecientes y luego
decrecientes: el dominio sube y baja de forma razonable sin salirse de 0–1.

## Verificación

`ruff`, `ruff format`, `mypy app` y `pytest` en verde.