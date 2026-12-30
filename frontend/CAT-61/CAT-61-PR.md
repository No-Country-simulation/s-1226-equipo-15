## Issue

Closes CAT-61 — https://linear.app/catlo/issue/CAT-61/vista-docente-04-recursos-de-aprendizaje
Issue padre: CAT-16.

## Qué cambia

Área de trabajo de `/docente/recursos` según el frame 04: cabecera con "Compartir recurso", "Nuevo material" (tipo, arrastrar o elegir archivo, título, tema, grupo, visibilidad), "Biblioteca" con filtro, y los dos avisos inferiores.

Es una demostración: datos de ejemplo, sin subida ni persistencia (no hay endpoint de recursos). "Compartir", las opciones "···" y la biblioteca completa avisan que aún no están disponibles.

Diferencias con el frame:
- SQL básico en lugar de Ciencias / "Aula Lumen" (D15).
- Se conservan la navegación lateral y la barra superior compartidas del proyecto (CAT-16).
- Color morado accesible del sistema en el tipo seleccionado; selectores nativos.

## Cómo probarlo

```bash
cd frontend
npm ci
npm run dev   # abrir http://localhost:3000/docente/recursos
```

## Checklist

- [ ] CI en verde (lint, tipos, tests y build)
- [x] Tests nuevos para el comportamiento nuevo
- [ ] Migraciones: no aplica
- [ ] README / documentación: sin cambios
- [x] ¿Se usó IA para generar este código? (sí / no / parcial): sí (Claude)
- [ ] Resultado de evals: no aplica
- [ ] Revisado por la otra persona del equipo
