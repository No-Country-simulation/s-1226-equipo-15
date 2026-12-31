## Issue

Closes CAT-62 — https://linear.app/catlo/issue/CAT-62/vista-estudiante-06-resultado-de-practica
Issue padre: CAT-16.

## Qué cambia

Vista `/estudiante/resultado` según el frame 06: resumen del resultado, comprensión por concepto, siguiente recomendación, siguiente sesión, bloque del docente, siguiente lección y resultados recientes.

Es una demostración: datos de ejemplo, sin conexión a la API.

Diferencias con el frame:
- SQL básico en lugar de Ciencias / «Aula Lumen» (D15).
- Se conservan la navegación lateral y la barra superior compartidas (CAT-16); no se reproducen la migaja, «Ayuda» ni el menú de usuario.
- Comparado contra una captura; medidas exactas no verificadas en Figma.

## Cómo probarlo

```bash
cd frontend
npm ci
npm run dev   # abrir http://localhost:3000/estudiante/resultado
```

## Checklist

- [ ] CI en verde (lint, tipos, tests y build)
- [x] Tests nuevos para el comportamiento nuevo
- [ ] Migraciones: no aplica
- [ ] README / documentación: sin cambios
- [x] ¿Se usó IA para generar este código? (sí / no / parcial): sí (Claude)
- [ ] Resultado de evals: no aplica
- [ ] Revisado por la otra persona del equipo
