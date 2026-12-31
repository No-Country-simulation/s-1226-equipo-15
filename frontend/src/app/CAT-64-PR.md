## Issue

Closes CAT-64 — https://linear.app/catlo/issue/CAT-64/vista-estudiante-05-examen-asignado
Issue padre: CAT-16.

## Qué cambia

Vista `/estudiante/examen` según el frame 05: evaluación asignada, pregunta con opciones y avance, resumen con última calificación, bloque del docente, acceso al temario y aviso de registro.

Es una demostración: datos de ejemplo, sin conexión a la API. No se guardan respuestas ni avance, y la pantalla lo indica.

Diferencias con el frame:
- SQL básico en lugar de Ciencias / «Aula Lumen» (D15).
- Se conservan la navegación lateral y la barra superior compartidas (CAT-16); no se reproducen la migaja, «Ayuda» ni el menú de usuario.
- Se añade el aviso de demostración.
- Comparado contra una captura; medidas exactas no verificadas en Figma.

## Cómo probarlo

```bash
cd frontend
npm ci
npm run dev   # abrir http://localhost:3000/estudiante/examen
```

## Checklist

- [ ] CI en verde (lint, tipos, tests y build)
- [x] Tests nuevos para el comportamiento nuevo
- [ ] Migraciones: no aplica
- [ ] README / documentación: sin cambios
- [x] ¿Se usó IA para generar este código? (sí / no / parcial): sí (Claude)
- [ ] Resultado de evals: no aplica
- [ ] Revisado por la otra persona del equipo
