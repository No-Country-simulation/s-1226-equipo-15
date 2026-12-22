"""EXPLAIN (ANALYZE, BUFFERS) de las consultas, con volumen.

Solo funciona sobre una base descartable cuyo nombre termine en _explain,
recién migrada y vacía.
"""
import os
from datetime import date

from sqlalchemy import create_engine, text

from app import progress_queries as q

TODAY = date(2027, 1, 8)

VOLUME = [
    "INSERT INTO users (email) SELECT 'u' || g || '@x.test' FROM generate_series(1, 1000) g",
    "INSERT INTO topics (name) SELECT 'Tema ' || g FROM generate_series(1, 30) g",
    """INSERT INTO quiz_attempts (user_id, topic_id, score, created_at)
       SELECT 1 + (g % 1000), 1 + ((g / 1000) % 30), (g * 37) % 101,
              timestamptz '2027-01-08 12:00+00' - ((g::bigint * 7919) % 259200) * interval '1 minute'
       FROM generate_series(1, 300000) g""",
    """INSERT INTO study_plan_items (user_id, topic_id, reason, status, scheduled_for)
       SELECT 1 + (g % 1000), 1 + ((g / 1000) % 30), 'volumen',
              (ARRAY['pending','in_progress','completed','completed','skipped'])[1 + (g / 1000) % 5],
              date '2027-01-08' - ((g / 1000) % 90)
       FROM generate_series(1, 50000) g""",
]


def main() -> None:
    engine = create_engine(os.environ["DATABASE_URL"])
    if not engine.url.database.endswith("_explain"):
        raise SystemExit("Usá una base descartable terminada en _explain")
    with engine.begin() as conn:
        if conn.execute(text("SELECT count(*) FROM users")).scalar():
            raise SystemExit("La base debe estar vacía")
        for sql in VOLUME:
            conn.execute(text(sql))
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
        conn.execute(text("VACUUM ANALYZE"))
        base = {"user_id": 42, "tz": q.DEFAULT_TZ, "today": TODAY}
        cases = {
            "Dominio por tema": (q.MASTERY_BY_TOPIC, {"user_id": 42, "mastery_window": 5}),
            "Temas más débiles": (q.WEAKEST_TOPICS, {"user_id": 42, "mastery_window": 5, "limit": 3}),
            "Evolución semanal": (q.WEEKLY_EVOLUTION, base | {"weeks": 6}),
            "Intentos por día": (q.ATTEMPTS_PER_DAY, base | {"days": 30}),
            "Plan activo": (q.ACTIVE_PLAN, {"user_id": 42}),
        }
        for title, (sql, params) in cases.items():
            plan = conn.execute(text("EXPLAIN (ANALYZE, BUFFERS) " + sql), params)
            print(f"\n## {title}\n\n```")
            print("\n".join(row[0] for row in plan))
            print("```")


if __name__ == "__main__":
    main()
