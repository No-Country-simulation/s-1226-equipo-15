# Flujo de trabajo, ramas y definición de terminado

Cada feature sigue el ciclo **pensada → implementada → testeada → desplegada**. Nada pasa a la siguiente etapa sin cumplir la anterior.

## 1. Ciclo y estados en Linear

| Etapa / estado | Qué significa |
| -- | -- |
| Backlog | Idea futura, aún sin spec |
| Todo | Cumple la definición de listo (DoR), es de la semana actual |
| In Progress | Hay rama activa |
| In Review | PR abierto, CI en verde, esperando revisión |
| Done | Mergeado, desplegado en staging y verificado |

## 2. Definición de listo (DoR)

- Criterios de aceptación escritos y comprobables.
- Contrato claro: endpoint, request y response, o pantalla y estados.
- Cambios de DB identificados.
- Si toca IA: qué se mide y cómo se valida.
- Tamaño máximo: **2 días**. Si es más grande, se parte.

## 3. Definición de terminado (DoD)

- [ ] Código mergeado a `main` por PR.
- [ ] Revisado por la otra persona del equipo.
- [ ] CI en verde (lint, tipos, tests, build).
- [ ] Tests nuevos para el comportamiento nuevo.
- [ ] Migraciones aplicadas y reversibles.
- [ ] Documentación de API o README actualizados.
- [ ] Desplegado en staging y verificado.
- [ ] Si toca IA: eval corrido y resultado registrado en el PR.

## 4. Ramas y GitHub

- Desarrollo sobre trunk con ramas cortas; **no hay rama `develop`**.
- `main`: protegida, siempre desplegable, solo entra por PR.
- Ramas de trabajo: usar el nombre que genera Linear (`usuario/cat-XX-titulo`), así el issue se enlaza solo.
- Vida máxima de una rama: **2 días**.
- Merge con **squash**, un commit limpio por feature.

### Commits

Formato `tipo(alcance): descripción`. Ejemplos: `feat(back): endpoint para corregir respuesta`, `fix(front): estado de carga en el chat`, `test(ia): caso de fuga de respuesta`, `chore(devops): pipeline de CI`.

### Pull requests

- Título con el ID del issue: `CAT-12 Corrección de respuestas`.
- Descripción: qué cambia, cómo probarlo, capturas si hay UI.
- Casilla obligatoria: **¿Se usó IA para generar este código?** (sí, no, parcial).
- Máximo ~400 líneas cambiadas; los PRs más grandes se parten.
- Se revisa en menos de 24 horas.
- Protección de `main`: 1 aprobación, CI en verde, sin push directo.

## 5. CI/CD

1. **En cada PR:** lint, tipos, tests y build (CAT-12).
2. **Merge a `main`:** despliegue automático a staging (CAT-13).
3. **Etiqueta `v0.x.0`:** despliegue a producción (se puede dejar para S5).

## 6. Cadencia semanal

- **Lunes:** planificar; mover issues a Todo solo si cumplen DoR.
- **Diario (5 min):** qué terminé, qué sigue, qué me bloquea.
- **Viernes:** demo corta, etiqueta de versión y revisión de métricas.
- **Domingo:** actualización de estado del proyecto en Linear.