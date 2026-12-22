"""Consultas agregadas del dashboard.

Todas filtran por user_id. El llamador debe obtener ese id de la
autenticación, nunca confiar en el que envíe el cliente.

Dominio de un tema = promedio de los últimos MASTERY_WINDOW intentos (0-100).
"""
from datetime import date

from sqlalchemy import text
from sqlalchemy.engine import Connection

MASTERY_WINDOW = 5
DEFAULT_TZ = "America/Argentina/Buenos_Aires"

_MASTERY_CTE = """
WITH ranked AS (
    SELECT topic_id, score, created_at,
           row_number() OVER (PARTITION BY topic_id
                              ORDER BY created_at DESC, id DESC) AS rn
    FROM quiz_attempts
    WHERE user_id = :user_id
),
mastery AS (
    SELECT topic_id,
           round(avg(score) FILTER (WHERE rn <= :mastery_window), 1) AS mastery,
           count(*) AS attempts,
           max(created_at) AS last_attempt_at
    FROM ranked
    GROUP BY topic_id
)
SELECT m.topic_id, t.name AS topic, m.mastery, m.attempts, m.last_attempt_at
FROM mastery m
JOIN topics t ON t.id = m.topic_id
"""

MASTERY_BY_TOPIC = _MASTERY_CTE + "ORDER BY t.name, m.topic_id"

WEAKEST_TOPICS = _MASTERY_CTE + """
ORDER BY m.mastery, m.attempts DESC, m.topic_id
LIMIT :limit
"""

WEEKLY_EVOLUTION = """
WITH bounds AS (
    SELECT date_trunc('week', CAST(:today AS date)::timestamp)::date AS this_week
),
weeks AS (
    SELECT this_week - 7 * n AS week_start
    FROM bounds, generate_series(0, CAST(:weeks AS int) - 1) AS n
),
stats AS (
    SELECT date_trunc('week', created_at AT TIME ZONE :tz)::date AS week_start,
           count(*) AS attempts,
           round(avg(score), 1) AS avg_score
    FROM quiz_attempts, bounds
    WHERE user_id = :user_id
      AND created_at >= (this_week - 7 * (CAST(:weeks AS int) - 1))::timestamp
                        AT TIME ZONE :tz
      AND created_at < (CAST(:today AS date) + 1)::timestamp AT TIME ZONE :tz
    GROUP BY 1
)
SELECT w.week_start, coalesce(s.attempts, 0) AS attempts, s.avg_score
FROM weeks w
LEFT JOIN stats s USING (week_start)
ORDER BY w.week_start
"""

ATTEMPTS_PER_DAY = """
WITH days AS (
    SELECT CAST(:today AS date) - n AS day
    FROM generate_series(0, CAST(:days AS int) - 1) AS n
),
counts AS (
    SELECT (created_at AT TIME ZONE :tz)::date AS day, count(*) AS attempts
    FROM quiz_attempts
    WHERE user_id = :user_id
      AND created_at >= (CAST(:today AS date) - (CAST(:days AS int) - 1))::timestamp
                        AT TIME ZONE :tz
      AND created_at < (CAST(:today AS date) + 1)::timestamp AT TIME ZONE :tz
    GROUP BY 1
)
SELECT d.day, coalesce(c.attempts, 0) AS attempts
FROM days d
LEFT JOIN counts c USING (day)
ORDER BY d.day
"""

ACTIVE_PLAN = """
SELECT i.id, i.topic_id, t.name AS topic, i.reason, i.status, i.scheduled_for
FROM study_plan_items i
JOIN topics t ON t.id = i.topic_id
WHERE i.user_id = :user_id
  AND i.status IN ('pending', 'in_progress')
ORDER BY i.scheduled_for, i.id
"""


def _rows(conn: Connection, sql: str, **params) -> list[dict]:
    return [dict(row) for row in conn.execute(text(sql), params).mappings()]


def mastery_by_topic(conn: Connection, user_id: int) -> list[dict]:
    return _rows(conn, MASTERY_BY_TOPIC, user_id=user_id,
                 mastery_window=MASTERY_WINDOW)


def weakest_topics(conn: Connection, user_id: int, limit: int = 3) -> list[dict]:
    return _rows(conn, WEAKEST_TOPICS, user_id=user_id,
                 mastery_window=MASTERY_WINDOW, limit=limit)


def weekly_evolution(conn: Connection, user_id: int, today: date,
                     weeks: int = 6, tz: str = DEFAULT_TZ) -> list[dict]:
    return _rows(conn, WEEKLY_EVOLUTION, user_id=user_id, today=today,
                 weeks=weeks, tz=tz)


def attempts_per_day(conn: Connection, user_id: int, today: date,
                     days: int = 30, tz: str = DEFAULT_TZ) -> list[dict]:
    return _rows(conn, ATTEMPTS_PER_DAY, user_id=user_id, today=today,
                 days=days, tz=tz)


def active_plan(conn: Connection, user_id: int) -> list[dict]:
    return _rows(conn, ACTIVE_PLAN, user_id=user_id)
