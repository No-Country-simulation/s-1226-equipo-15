"""STUB del esquema de S1. NO subir al repo del equipo si ya existen estas tablas."""
from alembic import op

revision = "0001_base_stub"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE users (
            id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            email text NOT NULL UNIQUE
        )""")
    op.execute("""
        CREATE TABLE topics (
            id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            name text NOT NULL
        )""")
    op.execute("""
        CREATE TABLE quiz_attempts (
            id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            user_id    bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            topic_id   bigint NOT NULL REFERENCES topics(id),
            score      numeric(5,2) NOT NULL CHECK (score BETWEEN 0 AND 100),
            created_at timestamptz NOT NULL DEFAULT now()
        )""")


def downgrade() -> None:
    op.execute("DROP TABLE quiz_attempts")
    op.execute("DROP TABLE topics")
    op.execute("DROP TABLE users")
