## Issue

Closes CAT-59 — https://linear.app/catlo/issue/CAT-59/vista-estudiante-02-tutor-ia-en-sesion

## Qué cambia

Vista "Tutor IA en sesión" (espacio de aprendizaje) en `/estudiante/tutor`, reutilizando la navegación y los componentes existentes. Usa datos de ejemplo y una respuesta simulada; no se conecta a la API.

Pendiente: comparar contra el frame 02 de Figma (no se revisó al implementar).
Contenido: se usa SQL básico según la decisión D15, no el contenido de Ciencias ni la marca "Aula Lumen" del diseño.

## Cómo probarlo

```bash
cd frontend
npm ci
npm run dev   # abrir http://localhost:3000/estudiante/tutor
```

## Checklist

- [ ] CI en verde (lint, tipos, tests y build)
- [ ] Tests nuevos para el comportamiento nuevo (no se agregaron)
- [ ] ¿Se usó IA para generar este código? (sí / no / parcial): sí (Claude)
- [ ] Revisado por la otra persona del equipo
