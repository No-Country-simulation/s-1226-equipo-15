## Issue

Closes CAT-65 — https://linear.app/catlo/issue/CAT-65/vista-estudiante-04-estudiar-un-tema
Issue padre: CAT-16.

## Qué cambia

Vista `/estudiante/temas` según el frame 04: cabecera, avance de la unidad, temario con estados, lección en curso con ejemplo, pregunta de repaso, materiales del docente y accesos al Tutor IA.

Es una demostración: datos de ejemplo, sin conexión a la API. Los PDF no se abren y "Continuar con el tema" avisa que la siguiente lección no está disponible.

Diferencias con el frame:
- SQL básico en lugar de Ciencias / «Aula Lumen» (D15).
- El avance se calcula desde el temario (1 de 4). El frame muestra «3 de 5», que no coincide con sus propios estados.
- Se conservan la navegación lateral y la barra superior compartidas (CAT-16).
- Los accesos al Tutor IA abren `/estudiante/tutor` sin enviar la pregunta.
- Comparado contra una captura; no se pudo abrir el archivo de Figma, así que las medidas exactas no están verificadas.

## Cómo probarlo

```bash
cd frontend
npm ci
npm run dev   # abrir http://localhost:3000/estudiante/temas
```

## Checklist

- [ ] CI en verde (lint, tipos, tests y build)
- [x] Tests nuevos para el comportamiento nuevo
- [ ] Migraciones: no aplica
- [ ] README / documentación: sin cambios
- [x] ¿Se usó IA para generar este código? (sí / no / parcial): sí (Claude)
- [ ] Resultado de evals: no aplica
- [ ] Revisado por la otra persona del equipo
