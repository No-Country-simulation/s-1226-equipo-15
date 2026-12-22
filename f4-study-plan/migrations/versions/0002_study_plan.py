"""Tabla study_plan_items e índices para las consultas de progreso."""
from alembic import op

revision = "0002_study_plan"
down_revision = "0001_base_stub"  # cambiar por el head actual del repo
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE study_plan_items (
            id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            user_id       bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            topic_id      bigint NOT NULL REFERENCES topics(id) ON DELETE RESTRICT,
            reason        text NOT NULL,
            status        text NOT NULL DEFAULT 'pending',
            scheduled_for date NOT NULL,
            created_at    timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT ck_study_plan_items_reason CHECK (btrim(reason) <> ''),
            CONSTRAINT ck_study_plan_items_status
                CHECK (status IN ('pending', 'in_progress', 'completed', 'skipped'))
        )""")
    op.execute("""
        CREATE INDEX ix_study_plan_items_user_status_date
            ON study_plan_items (user_id, status, scheduled_for)""")
    op.execute("""
        CREATE INDEX ix_study_plan_items_topic
            ON study_plan_items (topic_id)""")
    # Dominio por tema y temas débiles
    op.execute("""
        CREATE INDEX ix_quiz_attempts_user_topic_date
            ON quiz_attempts (user_id, topic_id, created_at DESC, id DESC)
            INCLUDE (score)""")
    # Evolución semanal e intentos por día
    op.execute("""
        CREATE INDEX ix_quiz_attempts_user_date
            ON quiz_attempts (user_id, created_at)
            INCLUDE (score)""")


def downgrade() -> None:
    op.execute("DROP INDEX ix_quiz_attempts_user_date")
    op.execute("DROP INDEX ix_quiz_attempts_user_topic_date")
    op.execute("DROP TABLE study_plan_items")  # elimina también sus índices
