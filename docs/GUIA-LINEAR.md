# Guía rápida: cómo trabajamos en Linear

> **Lee esto antes de tomar tu primer issue.** Está escrito para quienes nunca usaron Linear.
> Si algo no está claro, pregunta en el issue correspondiente: mejor preguntar antes que hacer trabajo duplicado.

## 1. El mapa: `CAT-xx` y `FX`

### `CAT-xx` es el identificador del issue

- Nuestro **equipo** en Linear se llama **`Catlo`**. Las siglas del equipo son `CAT`.
- Por eso cada tarea se llama **`CAT-15`**, **`CAT-14`**, etc. Es el número único de esa tarea dentro del equipo.
- Ese identificador se usa en todo: título del PR, nombre de la rama y enlaces.

### `FX` es la fase (el "paquete" de trabajo)

- **`F0`, `F1`, `F2`…** son las **fases del proyecto**. No son IDs de Linear: son el número que aparece al inicio del título del issue **padre**.
- Cada fase es un issue padre con tareas **hijas** (sub-issues).

```
Proyecto: AI Learning Mentor — Simulación No Country
│
├── F0 · Fundamentos, alcance y despliegue base   (CAT-5, etiqueta S1)
│   ├── CAT-11  Repositorio, protección de main y plantilla de PR
│   ├── CAT-12  CI: lint, tipos, tests y build
│   ├── CAT-13  Entorno staging
│   ├── CAT-14  Esqueleto del back
│   ├── CAT-15  Esquema de DB y seeds
│   ├── CAT-16  Esqueleto del front
│   ├── CAT-17  Curso de referencia
│   ├── CAT-18  Spike de IA
│   └── CAT-19  Preguntas de alcance
│
├── F1 · Tutor con RAG y chat  (CAT-6, S2)
├── F2 · Perfil y dominio del estudiante  (CAT-7, S2)
├── F3 · Quizzes y evaluador con rúbricas  (CAT-8, S3)
├── F4 · Planificador, dashboard y demo  (CAT-9, S4)
└── F5 · Servidor MCP, evals y entrega final  (CAT-10, S5)
```

**Regla práctica:** si el título empieza con `F#`, es el contenedor de una fase. Si es `CAT-n`, es una tarea concreta (puede ser hija de una fase).

### Las etiquetas

| Etiqueta | Significado |
| -- | -- |
| `S1`, `S2`, ... `S5` | Semana en la que se entrega |
| `Feature` | Es una fase (issue padre) |
| `back`, `front`, `db`, `ia`, `devops` | Área de trabajo |
| Prioridad *High* | Tarea crítica para la semana |

## 2. Estados: por dónde pasa una tarea

```
Backlog  →  Todo  →  In Progress  →  In Review  →  Done
             ↑            ↑              ↑            ↑
        ya tiene       hay rama      PR abierto   mergeado,
        spec lista     activa        y CI verde   en staging
```

| Estado | Qué significa | Quién lo pone |
| -- | -- | -- |
| **Backlog** | Idea futura; todavía sin spec | Quien la crea |
| **Todo** | Cumple la definición de listo; es de esta semana | Planificación del lunes |
| **In Progress** | Ya hay rama y estás trabajando | Tú, al crear la rama |
| **In Review** | PR abierto, CI en verde, esperando revisión | Tú, al abrir el PR |
| **Done** | Mergeado a `main`, desplegado y verificado | Quien mergea, tras aprobación |

**No saltes pasos:** no muevas a *Done* un issue sin PR mergeado, y no dejes un issue en *In Review* sin pedir revisión.

## 3. Paso a paso: desde tomar la tarea hasta completarla

### Paso 1 — Toma la tarea

1. Abre el tablero del proyecto y busca un issue en **Todo** (sin asignar o asignado a ti).
2. Asígnatelo y léelo **completo**: descripción, criterios de aceptación y notas.
3. Si algo no está claro, escribe un **comentario en el issue** antes de empezar. No asumas.

Plantilla de comentario al tomarla:

```text
Tomé CAT-15. Voy a crear la rama `jd3285201/cat-15-...`.
Duda: ¿la migración debe ser reversible desde el primer commit?
```

### Paso 2 — Verifica que esté lista (DoR)

Antes de programar, confirma que el issue tiene:

- [ ] Criterios de aceptación comprobables.
- [ ] Contrato claro (endpoint/request/response o pantalla y estados).
- [ ] Cambios de DB identificados (si los hay).
- [ ]Si toca IA: qué se mide y cómo se valida.
- [ ] Tamaño máximo: **2 días**. Si es más grande, se parte en otro issue.

Si falta algo, comenta en el issue y vuelve a *Backlog* o pide que se complete la spec.

### Paso 3 — Crea la rama desde el issue

- En el issue, usa el botón de Linear que genera la rama (**Crear rama / Start branch**).
- Se crea automáticamente un nombre como:

```text
jd3285201/cat-15-esquema-inicial-de-db-migraciones-y-seeds
```

- Ese nombre enlaza el issue con el PR automáticamente. **Trabaja siempre en esa rama; nunca hagas push a `main`.**

### Paso 4 — Implementa con commits pequeños

- Formato: `tipo(alcance): descripción`.
  - `feat(back): endpoint para corregir respuesta`
  - `fix(front): estado de carga en el chat`
  - `test(ia): caso de fuga de respuesta en el tutor`
  - `chore(devops): pipeline de CI`
- Cambios de comportamiento llevan **tests**.
- Sin secretos en el código: van en variables de entorno (`.env` fuera del repo).
- Sin datos personales reales: solo datos sintéticos.
- La rama vive **máximo 2 días**.

### Paso 5 — Abre el Pull Request

- Base: `main`. Compara tu rama contra `main`.
- Título: `CAT-15 Esquema inicial de DB...` (empieza por el ID del issue).
- Descripción (usa la plantilla `.github/PULL_REQUEST_TEMPLATE.md`):
  - qué cambia,
  - cómo probarlo (comandos exactos),
  - capturas si hay UI,
  - **¿Se usó IA para generar este código?** (sí / no / parcial),
  - resultado de evals si aplica.
- Mantén el PR por debajo de ~400 líneas. Si es más grande, pártelo.
- Al abrirlo, mueve el issue a **In Review**.

### Paso 6 — CI y revisión

- La CI debe pasar: **lint, tipos, tests y build**. Si falla, corrígelo antes de pedir revisión.
- Pide revisión a la otra persona del equipo. Objetivo: responder en **menos de 24 h**.
- Atiende los comentarios con commits nuevos en la misma rama; el PR se actualiza solo.

### Paso 7 — Merge y cierre

1. Con la aprobación y la CI en verde, haz **squash and merge** a `main`.
2. Mueve el issue a **Done**.
3. Verifica el despliegue en staging (si aplica).
4. Deja un comentario en el issue con el enlace del PR y, si hay UI, una captura.

## 4. Errores comunes que queremos evitar

| Error | En su lugar |
| -- | -- |
| Push directo a `main` | Rama + PR siempre |
| Cambiar a *Done* sin PR mergeado | *In Review* → aprobación → merge → *Done* |
| PR de 1000 líneas | Partir en issues/PRs pequeños |
| "Ya lo hice" sin comentar nada | Comentar al tomar, al abrir PR y al cerrar |
| Datos reales de estudiantes o secretos en el repo | Datos sintéticos y variables de entorno |
| Dejar una tarea en *In Review* semanas | Pedir revisión y recordar en el daily |

## 5. El equipo y quién hace qué

Somos **5 personas + el usuario "Linear"** (es el bot/asistente del workspace, no una persona: no se le asignan tareas).

| Persona | Rol | Zona | Se encarga de | Tareas F0 |
| -- | -- | -- | -- | -- |
| José de Jesús Arias Durán | BI Analyst · Junior | México | Datos, contenido y despliegue | CAT-17 (curso SQL), CAT-13 (staging) |
| Lazaro Gomez Vitolo | AI Engineer · Junior | Argentina | Backend e infraestructura | CAT-14 (back), CAT-12 (CI) |
| José Cardozo Vera | Data Scientist · Junior | Argentina | IA y definición de alcance | CAT-18 (spike de LLM), CAT-19 (alcance) |
| Valery Arauco | Full Stack · Junior | Bolivia | Front y base de datos | CAT-16 (front), CAT-15 (DB) |
| Jose Morales (tú) | AI Engineer · Junior | Colombia | Fundamentos y coordinación | CAT-11 (repo y base) |
| Linear (bot) | Asistente del workspace | — | Automatizaciones | Ninguna |

> Estamos en zonas horarias distintas (México, Argentina, Bolivia y Colombia), así que trabajamos **en asíncrono por defecto**. Si necesitas una respuesta rápida, menciona a la persona en un comentario del issue.

### A quién pedirle la revisión

La revisión la hace **otra persona**, no quien escribió el código:

| Si tu tarea es de… | Pídele revisión a… |
| -- | -- |
| Back o CI (Lazaro) | Jose Morales o Valery |
| Front o DB (Valery) | Lazaro o Jose Morales |
| IA o alcance (José Cardozo / José Arias) | Jose Morales o Lazaro |
| Fundamentos / repo (Jose Morales) | Lazaro o cualquier compañero |

**Regla:** nadie aprueba su propio PR. Si la persona que normalmente revisa está ocupada, busca otra y comentalo en el PR.

## 6. Enlaces útiles

- Repo: https://github.com/No-Country-simulation/s-1226-equipo-15
- Documentación base: `docs/README.md` en el repo
- Flujo detallado y DoD: `docs/flujo-de-trabajo.md`
- Uso responsable de IA y métricas: `docs/process/uso-responsable-de-ia.md`

> **Resumen de oro:** `CAT-xx` = tarea · `FX` = fase · `S#` = semana ·
> *Backlog → Todo → In Progress → In Review → Done* · rama con nombre de Linear → PR → revisión → squash a `main`.