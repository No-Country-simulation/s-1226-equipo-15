"""Requiere TEST_DATABASE_URL apuntando a una base descartable *_test."""
import os
from datetime import date, datetime, timezone

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError

from app import progress_queries as q
from scripts.seed_demo import seed

URL = os.environ["TEST_DATABASE_URL"]
assert make_url(URL).database.endswith("_test"), "Los tests borran tablas"
TODAY = date(2027, 1, 8)  # viernes


def _config() -> Config:
    cfg = Config("alembic.ini")
    cfg.attributes["url"] = URL
    return cfg


@pytest.fixture(scope="module")
def engine():
    command.downgrade(_config(), "base")
    command.upgrade(_config(), "head")
    eng = create_engine(URL)
    yield eng
    eng.dispose()
    command.downgrade(_config(), "base")


@pytest.fixture
def conn(engine):
    with engine.connect() as connection:
        tx = connection.begin()
        yield connection
        tx.rollback()


def _user(conn, email):
    return conn.execute(text("INSERT INTO users (email) VALUES (:e) RETURNING id"),
                        {"e": email}).scalar_one()


def _topic(conn, name):
    return conn.execute(text("INSERT INTO topics (name) VALUES (:n) RETURNING id"),
                        {"n": name}).scalar_one()


def _attempt(conn, user, topic, score, when):
    conn.execute(text(
        "INSERT INTO quiz_attempts (user_id, topic_id, score, created_at) "
        "VALUES (:u, :t, :s, :c)"), {"u": user, "t": topic, "s": score, "c": when})


def _utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


def _item(conn, user, topic, **over):
    values = {"u": user, "t": topic, "r": "motivo", "s": "pending", "d": TODAY} | over
    conn.execute(text(
        "INSERT INTO study_plan_items (user_id, topic_id, reason, status, scheduled_for) "
        "VALUES (:u, :t, :r, :s, :d)"), values)


def test_cardinalidad_1_a_n(conn):
    user, topic = _user(conn, "a@x.test"), _topic(conn, "A")
    _item(conn, user, topic)
    _item(conn, user, topic)
    assert len(q.active_plan(conn, user)) == 2


@pytest.mark.parametrize("bad", [{"s": "done"}, {"r": "   "}, {"r": None},
                                 {"d": None}, {"u": 999999}, {"t": 999999}])
def test_restricciones(conn, bad):
    user, topic = _user(conn, "a@x.test"), _topic(conn, "A")
    with pytest.raises(IntegrityError):
        _item(conn, **{"user": user, "topic": topic} | {
            {"u": "user", "t": "topic"}.get(k, k): v for k, v in bad.items()})


def test_dominio_usa_los_ultimos_5_y_ordena_debiles(conn):
    user = _user(conn, "a@x.test")
    strong, weak = _topic(conn, "Fuerte"), _topic(conn, "Débil")
    for day, score in enumerate([0, 80, 80, 80, 80, 80], start=1):
        _attempt(conn, user, strong, score, _utc(2027, 1, day, 12))
    _attempt(conn, user, weak, 30, _utc(2027, 1, 2, 12))
    mastery = {r["topic_id"]: r for r in q.mastery_by_topic(conn, user)}
    assert mastery[strong]["mastery"] == 80 and mastery[strong]["attempts"] == 6
    assert [r["topic_id"] for r in q.weakest_topics(conn, user)] == [weak, strong]


def test_dias_y_semanas_respetan_zona_horaria_y_rellenan_huecos(conn):
    user, topic = _user(conn, "a@x.test"), _topic(conn, "A")
    # Lunes 4/1 01:00 UTC = domingo 3/1 22:00 en Argentina
    _attempt(conn, user, topic, 50, _utc(2027, 1, 4, 1))
    _attempt(conn, user, topic, 90, _utc(2027, 1, 8, 12))
    _attempt(conn, user, topic, 10, _utc(2027, 1, 9, 12))  # posterior a TODAY
    days = q.attempts_per_day(conn, user, TODAY, days=7)
    assert [d["day"].day for d in days] == [2, 3, 4, 5, 6, 7, 8]
    assert [d["attempts"] for d in days] == [0, 1, 0, 0, 0, 0, 1]
    weeks = q.weekly_evolution(conn, user, TODAY, weeks=3)
    assert [w["week_start"] for w in weeks] == [
        date(2026, 12, 21), date(2026, 12, 28), date(2027, 1, 4)]
    assert [w["attempts"] for w in weeks] == [0, 1, 1]
    assert [w["avg_score"] for w in weeks] == [None, 50, 90]


def test_aislamiento_entre_estudiantes(conn):
    ana, bruno = _user(conn, "a@x.test"), _user(conn, "b@x.test")
    topic = _topic(conn, "A")
    _attempt(conn, bruno, topic, 90, _utc(2027, 1, 5, 12))
    _item(conn, bruno, topic)
    assert q.mastery_by_topic(conn, ana) == []
    assert q.weakest_topics(conn, ana) == []
    assert q.active_plan(conn, ana) == []
    assert sum(d["attempts"] for d in q.attempts_per_day(conn, ana, TODAY)) == 0
    assert sum(w["attempts"] for w in q.weekly_evolution(conn, ana, TODAY)) == 0


def test_seed_es_repetible_y_cubre_varias_semanas(conn):
    def counts():
        return conn.execute(text(
            "SELECT (SELECT count(*) FROM users), (SELECT count(*) FROM topics), "
            "(SELECT count(*) FROM quiz_attempts), "
            "(SELECT count(*) FROM study_plan_items)")).one()

    seed(conn, TODAY)
    first = counts()
    ids = seed(conn, TODAY)
    assert counts() == first
    for user_id in ids.values():
        weeks = q.weekly_evolution(conn, user_id, TODAY, weeks=6)
        assert sum(w["attempts"] > 0 for w in weeks) >= 5
        assert q.active_plan(conn, user_id)


def test_migracion_reversible(engine):
    command.downgrade(_config(), "0001_base_stub")
    insp = inspect(engine)
    assert "study_plan_items" not in insp.get_table_names()
    names = {i["name"] for i in insp.get_indexes("quiz_attempts")}
    assert not names & {"ix_quiz_attempts_user_date",
                        "ix_quiz_attempts_user_topic_date"}
    command.upgrade(_config(), "head")
    assert "study_plan_items" in inspect(engine).get_table_names()
