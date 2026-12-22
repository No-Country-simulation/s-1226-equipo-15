"""Datos de demo: 2 estudiantes con 6 semanas de historial.

Se puede ejecutar varias veces: solo borra y recrea a los usuarios demo.
Uso: python -m scripts.seed_demo [--today 2027-01-08]
"""
import argparse
import os
import random
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection

from app.progress_queries import DEFAULT_TZ

DAYS = 42
# tema: (puntaje inicial, mejora total en 6 semanas)
STUDENTS = {
    "demo-ana@example.com": {
        "Variables y tipos": (70, 22), "Condicionales": (60, 25),
        "Bucles": (45, 25), "Funciones": (38, 20), "Recursión": (30, 10),
    },
    "demo-bruno@example.com": {
        "Variables y tipos": (55, 20), "Condicionales": (40, 15),
        "Bucles": (35, 12),
    },
}
# (tema, motivo, estado, días respecto de hoy)
PLANS = {
    "demo-ana@example.com": [
        ("Bucles", "Practicar bucles anidados", "completed", -14),
        ("Condicionales", "Repaso programado", "skipped", -7),
        ("Recursión", "Dominio más bajo del curso", "in_progress", 0),
        ("Funciones", "Reforzar parámetros y retorno", "pending", 2),
        ("Recursión", "Segundo repaso espaciado", "pending", 5),
    ],
    "demo-bruno@example.com": [
        ("Variables y tipos", "Base para los temas siguientes", "completed", -10),
        ("Bucles", "Dominio más bajo del curso", "pending", 1),
    ],
}


def _topic_id(conn: Connection, name: str) -> int:
    found = conn.execute(
        text("SELECT id FROM topics WHERE name = :n ORDER BY id LIMIT 1"),
        {"n": name}).scalar()
    if found is not None:
        return found
    return conn.execute(
        text("INSERT INTO topics (name) VALUES (:n) RETURNING id"),
        {"n": name}).scalar_one()


def seed(conn: Connection, today: date) -> dict[str, int]:
    rng = random.Random(15)
    tz = ZoneInfo(DEFAULT_TZ)
    emails = list(STUDENTS)

    for table in ("study_plan_items", "quiz_attempts"):
        conn.execute(text(
            f"DELETE FROM {table} WHERE user_id IN "
            "(SELECT id FROM users WHERE email = ANY(:e))"), {"e": emails})
    conn.execute(text("DELETE FROM users WHERE email = ANY(:e)"), {"e": emails})

    ids = {}
    for email, topics in STUDENTS.items():
        user_id = conn.execute(
            text("INSERT INTO users (email) VALUES (:e) RETURNING id"),
            {"e": email}).scalar_one()
        ids[email] = user_id
        topic_ids = {name: _topic_id(conn, name) for name in topics}

        attempts = []
        for offset in range(DAYS, 0, -1):  # hasta ayer: nada en el futuro
            if rng.random() < 0.3:         # días sin estudiar
                continue
            day = today - timedelta(days=offset)
            progress = (DAYS - offset) / (DAYS - 1)
            for name in rng.sample(list(topics), k=rng.randint(1, 2)):
                start, gain = topics[name]
                score = start + gain * progress + rng.uniform(-6, 6)
                moment = time(rng.randint(18, 22), rng.randint(0, 59))
                attempts.append({
                    "u": user_id, "t": topic_ids[name],
                    "s": round(min(100.0, max(0.0, score)), 2),
                    "c": datetime.combine(day, moment, tzinfo=tz),
                })
        conn.execute(text(
            "INSERT INTO quiz_attempts (user_id, topic_id, score, created_at) "
            "VALUES (:u, :t, :s, :c)"), attempts)

        conn.execute(text(
            "INSERT INTO study_plan_items "
            "(user_id, topic_id, reason, status, scheduled_for) "
            "VALUES (:u, :t, :r, :st, :d)"),
            [{"u": user_id, "t": topic_ids[name], "r": reason, "st": status,
              "d": today + timedelta(days=delta)}
             for name, reason, status, delta in PLANS[email]])
    return ids


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--today", type=date.fromisoformat,
                        default=datetime.now(ZoneInfo(DEFAULT_TZ)).date())
    args = parser.parse_args()
    engine = create_engine(os.environ["DATABASE_URL"])
    with engine.begin() as conn:
        print(seed(conn, args.today))


if __name__ == "__main__":
    main()
