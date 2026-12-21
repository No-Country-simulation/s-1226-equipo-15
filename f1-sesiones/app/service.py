import asyncio
import logging

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from .db import Message, StudySession
from .tutor import Tutor, Usage

HISTORY_LIMIT = 20
log = logging.getLogger(__name__)


class SessionNotFound(Exception):
    pass


class ConversationService:
    def __init__(self, db: sessionmaker, tutor: Tutor):
        self.db, self.tutor = db, tutor

    def create(self, student_id: str, course_id: str) -> StudySession:
        with self.db() as s:
            session = StudySession(student_id=student_id, course_id=course_id)
            s.add(session)
            s.commit()
            return session

    def _owned(self, s, student_id: str, session_id: str) -> StudySession:
        # Ajena o inexistente dan el mismo error: no se revela que existe.
        session = s.get(StudySession, session_id)
        if session is None or session.student_id != student_id:
            raise SessionNotFound
        return session

    def get(self, student_id: str, session_id: str) -> StudySession:
        with self.db() as s:
            session = self._owned(s, student_id, session_id)
            session.messages  # carga antes de cerrar la conexión
            return session

    def start_turn(self, student_id: str, session_id: str, content: str):
        """Valida el acceso y guarda la pregunta antes de abrir el stream."""
        with self.db() as s:
            course_id = self._owned(s, student_id, session_id).course_id
            s.add(Message(session_id=session_id, role="user", content=content, status="complete"))
            s.flush()
            rows = s.scalars(
                select(Message)
                .where(Message.session_id == session_id, Message.status == "complete")
                .order_by(Message.id.desc())
                .limit(HISTORY_LIMIT)
            ).all()
            history = [{"role": m.role, "content": m.content} for m in reversed(rows)]
            reply = Message(session_id=session_id, role="assistant", status="pending")
            s.add(reply)
            s.commit()
            return course_id, history, reply.id

    async def reply(self, course_id: str, history: list[dict], message_id: int):
        parts, usage, status = [], Usage(0, 0), "interrupted"
        try:
            async for item in self.tutor.stream(course_id, history):
                if isinstance(item, Usage):
                    usage = item
                else:
                    parts.append(item)
                    yield "token", {"text": item}
            status = "complete"
        except asyncio.CancelledError:
            raise
        except Exception:
            status = "error"
            log.exception("Fallo del tutor, mensaje %s", message_id)
        finally:
            with self.db() as s:
                msg = s.get(Message, message_id)
                msg.content, msg.status = "".join(parts), status
                msg.input_tokens, msg.output_tokens = usage.input_tokens, usage.output_tokens
                s.commit()
        if status == "error":
            yield "error", {"error": {"code": "tutor_error",
                                      "message": "El tutor no pudo responder.", "details": []}}
        else:
            yield "done", {"message_id": message_id, "input_tokens": usage.input_tokens,
                           "output_tokens": usage.output_tokens}
