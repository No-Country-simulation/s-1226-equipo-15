# Agente tutor

    pip install pytest
    python -m pytest -q

Integración: implementar `LLMClient.stream(system, user)` con el proveedor elegido y
consumir `answer(...)` desde el endpoint (p. ej. SSE).

El servidor debe guardar `hints_given` por estudiante y ejercicio; no lo aceptes del cliente.
