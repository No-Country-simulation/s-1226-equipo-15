# AI Learning Mentor — Simulación No Country (Equipo 15)

Mentor de aprendizaje con IA para un curso de referencia de **SQL básico**. La lógica de dominio vive en servicios; la API REST (y más adelante un servidor MCP) son capas finas sobre esos servicios.

## Estado del proyecto

| Tarea | Alcance | Estado en Linear |
| -- | -- | -- |
| CAT-5 | F0 · Fundamentos, alcance y despliegue base | In Review |
| CAT-11 | Repo, protección de `main`, plantilla de PR | In Progress |
| CAT-12 | CI: lint, tipos, tests y build | Todo |
| CAT-13 | Entorno staging | Todo |
| CAT-14 | Esqueleto del back | Todo |
| CAT-15 | Esquema de DB, migraciones y seeds | Todo |
| CAT-16 | Esqueleto del front | In Progress |
| CAT-17 | Curso de referencia (SQL básico) | Todo |
| CAT-18 | Spike de IA | Todo |
| CAT-19 | Alcance y requisitos | Todo |

## Estructura

```
backend/                 FastAPI por capas (routes → controllers → services → repositories)
  app/api/routes/        Endpoints HTTP (incluye GET /health)
  app/domain/            Servicios y repositorios: aquí vive la lógica
  app/db/                Engine y sesión de SQLAlchemy
  app/ai/                Contratos de salidas estructuradas y RAG (spike S1)
  migrations/versions/   Migraciones Alembic (reversibles)
  seeds/                 Datos sintéticos (sin datos personales reales)
  tests/                 Tests unitarios y de integración
content/sql-basico/      Material del curso de referencia (12 temas)
docs/                    Arquitectura, modelo de datos, decisiones, alcance e IA
  modelo-datos.dbml      Fuente de verdad del esquema (19 tablas, validado con Figma)
.github/workflows/       CI y plantilla de despliegue a staging
```

## Puesta en marcha (local)

```bash
cp backend/.env.example backend/.env
docker compose up --build
curl http://localhost:8000/health
```

Sin Docker:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e "backend[dev]"
uvicorn app.main:app --app-dir backend --reload
```

## Comandos que ejecuta la CI (para correr lo mismo en local)

```bash
ruff check backend
mypy backend/app
pytest backend/tests -q
python -m build backend --outdir dist
```

## Convenciones

- Ramas cortas con el nombre que genera Linear (`usuario/cat-XX-...`), squash merge a `main`.
- Commits: `tipo(alcance): descripción` (`feat(back)`, `test(ia)`, `chore(devops)`...).
- PR con ID del issue, checklist y declaración de uso de IA. Ver `.github/PULL_REQUEST_TEMPLATE.md`.
- `main` protegida: PR obligatorio, 1 aprobación y CI en verde. Procedimiento: `docs/process/proteccion-main.md`.
- Datos de desarrollo: **solo sintéticos**. Secretos: **solo variables de entorno**, nunca en el repo.

## Documentación

- Arquitectura y contrato de API: `docs/arquitectura.md`
- Modelo de datos (DBML, fuente de verdad): `docs/modelo-datos.dbml`
- Decisiones cerradas y abiertas: `docs/decisiones.md`
- Alcance y preguntas al mentor: `docs/alcance.md`
- Uso responsable de IA y métricas: `docs/process/uso-responsable-de-ia.md`
- Estados de la UI asumidos: `docs/estados-asumidos.md`
- Spike de IA: `docs/spike-ia.md` (pendiente — CAT-18)
- Staging: `docs/staging.md` (pendiente — CAT-13)
