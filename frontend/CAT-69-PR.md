## Issue

Closes CAT-69 — https://linear.app/catlo/issue/CAT-69/vista-docente-03-seguimiento-individual
Issue padre: CAT-16.

## Qué cambia

Área de trabajo de `/docente/seguimiento` según el frame 03: cabecera, ficha del estudiante, tres indicadores, calificaciones recientes, plan acordado, últimos resultados y observación.

Es una demostración: datos de ejemplo, sin conexión a la API. "Añadir nota", "Ver expediente", "Registrar nuevo acuerdo" y "Añadir observación" avisan que aún no están disponibles.

Diferencias con el frame:
- SQL básico en lugar de Ciencias (D15).
- Se conservan la navegación lateral y la barra superior compartidas (CAT-16).
- Colores accesibles del sistema visual.
- Comparado contra una captura; no hubo acceso al archivo de Figma, así que las medidas exactas no están verificadas.

Datos del frame que se mantienen pero no cuadran entre sí (revisar con diseño):
- La última revisión es el 12 feb, pero la gráfica llega hasta mayo.
- La gráfica y la tabla muestran notas y fechas que no se corresponden.
- "+0.8 este mes" no coincide con la subida de abril a mayo (+0.6).

## Cómo probarlo

```bash
cd frontend
npm ci
npm run dev   # abrir http://localhost:3000/docente/seguimiento
```

## Checklist

- [ ] CI en verde (lint, tipos, tests y build)
- [x] Tests nuevos para el comportamiento nuevo
- [ ] Migraciones: no aplica
- [ ] README / documentación: sin cambios
- [x] ¿Se usó IA para generar este código? (sí / no / parcial): sí (Claude)
- [ ] Resultado de evals: no aplica
- [ ] Revisado por la otra persona del equipo
