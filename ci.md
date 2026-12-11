# CI

Workflow: `.github/workflows/ci.yml`. Corre en cada PR hacia `main` y en cada push a `main`.

## Qué corre

| Job | Pasos |
|---|---|
| `backend` | `ruff check` → `ruff format --check` → `mypy app` → `pytest` (con Postgres + pgvector) → `docker build` (si existe `backend/Dockerfile`) |
| `frontend` | `npm ci` → `npm run lint` → `npm run typecheck` → `npm test` → `npm run build` |
| `ci-ok` | Falla si `backend` o `frontend` no terminan en `success`. |

- **Falla visible:** cualquier paso que falle pone el check del PR en rojo. `ci-ok` es el único check que se marca como requerido en la protección de `main`, así nunca queda un job sin proteger ni bloqueado.
- **Caché:** dependencias de pip y npm (`setup-python` / `setup-node`) y caché de build de Next.js. Objetivo: < 5 min con caché caliente.
- **Sin secretos:** los tests usan `LLM_PROVIDER=fake` y datos sintéticos. CI no necesita claves de API.
- **Concurrencia:** un push nuevo cancela la ejecución anterior del mismo PR.

## Contrato que deben cumplir back y front

El workflow solo funciona si el repo respeta esto. Es parte de la tarea de esqueletos.

**Back (`backend/`)**
- `requirements.txt` (runtime) y `requirements-dev.txt` (primera línea: `-r requirements.txt`; después `ruff`, `mypy`, `pytest`, `pytest-cov`, `httpx`).
- Código en `backend/app/`, tests en `backend/tests/`.
- Config en `backend/pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.mypy]
python_version = "3.12"
strict = true
ignore_missing_imports = true

[tool.pytest.ini_options]
testpaths = ["tests"]
```

**Front (`frontend/`, Next.js)**
- `package-lock.json` commiteado (necesario para `npm ci` y la caché).
- Scripts en `package.json`: `lint`, `typecheck` (`tsc --noEmit`), `test` (p. ej. `vitest run`), `build`.

> Si en S1 se decide **Streamlit** para la demo, el job `frontend` se reemplaza por uno de Python
> (`ruff` + `mypy` + `pytest` sobre `frontend/`) con el mismo esquema que `backend`. El resto no cambia.

## Correr lo mismo en local

Requisitos: Python 3.12, Node 22, Docker (opcional, para el build del back).

```bash
# Postgres con pgvector igual al de CI
docker run -d --name pg-ci -p 5432:5432 \
  -e POSTGRES_USER=test -e POSTGRES_PASSWORD=test -e POSTGRES_DB=test \
  pgvector/pgvector:pg16

scripts/ci-local.sh          # back + front
scripts/ci-local.sh back     # solo back
scripts/ci-local.sh front    # solo front
```

Recomendado dentro de un entorno virtual (`python -m venv .venv && source .venv/bin/activate`).

## Cuando CI falla

1. Abrí el job en rojo desde el PR y mirá el primer paso que falló.
2. Reproducilo con `scripts/ci-local.sh back|front`.
3. Arreglos automáticos de estilo: `ruff check --fix . && ruff format .` (back), `npm run lint -- --fix` (front).

## Pendiente fuera de esta tarea

- Marcar `CI OK` como check requerido en la protección de `main`.
- Despliegue a staging al mergear y etiquetas de versión a producción (otra issue de CD).
