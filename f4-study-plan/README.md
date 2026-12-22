# F4 · Plan de estudio y consultas de progreso

## Supuestos a confirmar contra el esquema de S1
- Python, PostgreSQL, SQLAlchemy y Alembic.
- Existen `users(id)`, `topics(id, name)` y
  `quiz_attempts(id, user_id, topic_id, score 0-100, created_at timestamptz)`.
- Dominio = promedio de los últimos 5 intentos del tema. Si el perfil de S2 ya
  guarda el dominio, el dashboard debe leer ese valor.
- Días y semanas (de lunes a domingo) en hora de Argentina (parámetro `tz`).

## Integrar en el repo
1. No copiar `0001_base_stub.py`, `alembic.ini` ni `env.py` si ya existen.
2. En `0002_study_plan.py`, poner en `down_revision` el head actual
   (`alembic heads`).
3. Si los nombres de tablas o columnas difieren, ajustar la migración, las
   consultas, el seed y los tests.
4. Si `quiz_attempts` ya tiene índices equivalentes, no crear duplicados.
5. En los tests, `_user`, `_topic` y `_attempt` deben completar las columnas
   obligatorias propias del equipo. El test de reversibilidad usa el id
   `0001_base_stub`: cambiarlo por el mismo `down_revision`.

## Ejecutar
    pip install -r requirements.txt
    export DATABASE_URL=postgresql+psycopg://USUARIO:CLAVE@localhost:5432/mentor
    alembic upgrade head
    python -m scripts.seed_demo
    TEST_DATABASE_URL=postgresql+psycopg://USUARIO:CLAVE@localhost:5432/mentor_test python -m pytest

Los tests borran las tablas de la base `_test`.
`alembic downgrade -1` elimina `study_plan_items` **y sus datos**.
