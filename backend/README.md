# AI Learning Mentor API

## Inicio local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
# Ajusta DATABASE_URL en .env si hace falta
uvicorn app.main:create_app --factory --reload
```

La raíz `GET /` redirige a la documentación en `GET /docs`. El chequeo de salud está en `GET /health`.

