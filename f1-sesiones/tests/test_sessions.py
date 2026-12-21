import asyncio
import time

import jwt
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.tutor import Usage

SECRET = "secreto-solo-para-tests-0123456789abcdef"


class FakeTutor:
    fail = False

    async def stream(self, course_id, history):
        self.history = history
        yield "Pista: "
        if self.fail:
            raise RuntimeError("boom")
        yield "revisa la unidad 1."
        yield Usage(12, 7)


def auth(student="ana", exp=300):
    token = jwt.encode({"sub": student, "exp": int(time.time()) + exp}, SECRET, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def tutor():
    return FakeTutor()


@pytest.fixture
def client(tmp_path, tutor):
    return TestClient(create_app(f"sqlite:///{tmp_path}/t.db", SECRET, tutor))


def new_session(client):
    r = client.post("/sessions", json={"course_id": "python-101"}, headers=auth())
    assert r.status_code == 201
    return f"/sessions/{r.json()['id']}"


def send(client, url, text="¿Qué es una lista?", who="ana"):
    return client.post(f"{url}/messages", json={"content": text}, headers=auth(who))


def test_stream_history_and_tokens(client, tutor):
    url = new_session(client)
    r = send(client, url)
    assert r.headers["content-type"].startswith("text/event-stream")
    assert r.text.count("event: token") == 2 and "event: done" in r.text
    msgs = client.get(url, headers=auth()).json()["messages"]
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[1]["content"] == "Pista: revisa la unidad 1."
    assert (msgs[1]["status"], msgs[1]["input_tokens"], msgs[1]["output_tokens"]) == ("complete", 12, 7)
    send(client, url, "Otra duda")
    assert [m["role"] for m in tutor.history] == ["user", "assistant", "user"]


def test_other_student_cannot_read_or_write(client):
    url = new_session(client)
    for r in (client.get(url, headers=auth("luis")), send(client, url, who="luis")):
        assert r.status_code == 404
        assert r.json()["error"]["code"] == "session_not_found"
    assert client.get(url, headers=auth()).json()["messages"] == []


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer x"}, auth(exp=-10)])
def test_unauthorized(client, headers):
    r = client.post("/sessions", json={"course_id": "c"}, headers=headers)
    assert r.status_code == 401 and r.json()["error"]["code"] == "unauthorized"


@pytest.mark.parametrize("body", [{}, {"content": "   "}, {"content": "a" * 4001},
                                  {"content": "hola", "extra": 1}])
def test_validation(client, body):
    r = client.post(f"{new_session(client)}/messages", json=body, headers=auth())
    assert r.status_code == 422 and r.json()["error"]["code"] == "validation_error"


def test_tutor_failure_is_persisted(client, tutor):
    url, tutor.fail = new_session(client), True
    r = send(client, url)
    assert "event: error" in r.text and "boom" not in r.text
    last = client.get(url, headers=auth()).json()["messages"][-1]
    assert (last["status"], last["content"]) == ("error", "Pista: ")


def test_interrupted_stream_keeps_partial(tmp_path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.db import Base
    from app.service import ConversationService

    engine = create_engine(f"sqlite:///{tmp_path}/i.db")
    Base.metadata.create_all(engine)
    service = ConversationService(sessionmaker(engine, expire_on_commit=False), FakeTutor())
    sid = service.create("ana", "c").id

    async def cut():
        stream = service.reply(*service.start_turn("ana", sid, "hola"))
        await anext(stream)
        await stream.aclose()

    asyncio.run(cut())
    last = service.get("ana", sid).messages[-1]
    assert (last.status, last.content) == ("interrupted", "Pista: ")
