import json
import os
from uuid import UUID

import jwt
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from starlette.exceptions import HTTPException

from .db import Base
from .schemas import ErrorResponse, MessageCreate, SessionCreate, SessionDetail, SessionOut
from .service import ConversationService, SessionNotFound
from .tutor import PlaceholderTutor, Tutor

bearer = HTTPBearer(auto_error=False)


def error(status: int, code: str, message: str, details=None, headers=None) -> JSONResponse:
    body = {"error": {"code": code, "message": message, "details": details or []}}
    return JSONResponse(body, status_code=status, headers=headers)


def create_app(database_url: str | None = None, jwt_secret: str | None = None,
               tutor: Tutor | None = None) -> FastAPI:
    secret = jwt_secret or os.environ.get("JWT_SECRET", "")
    if len(secret) < 32:
        raise RuntimeError("JWT_SECRET debe tener al menos 32 caracteres")
    engine = create_engine(database_url or os.environ.get("DATABASE_URL", "sqlite:///tutor.db"))
    Base.metadata.create_all(engine)  # MVP: cambiar por migraciones
    service = ConversationService(sessionmaker(engine, expire_on_commit=False),
                                  tutor or PlaceholderTutor())

    def student(cred: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
        try:
            claims = jwt.decode(cred.credentials if cred else "", secret, algorithms=["HS256"],
                                options={"require": ["sub", "exp"]})
            if claims["sub"]:
                return claims["sub"]
        except jwt.InvalidTokenError:
            pass
        raise HTTPException(401, "Token ausente o inválido", {"WWW-Authenticate": "Bearer"})

    errors = {c: {"model": ErrorResponse} for c in (401, 404, 422, 500)}
    app = FastAPI(title="AI Learning Mentor - Sesiones", version="0.1.0", responses=errors)

    @app.exception_handler(SessionNotFound)
    def not_found(_: Request, __):
        return error(404, "session_not_found", "Sesión no encontrada")

    @app.exception_handler(RequestValidationError)
    def invalid(_: Request, exc: RequestValidationError):
        details = [{"field": ".".join(map(str, e["loc"])), "message": e["msg"]} for e in exc.errors()]
        return error(422, "validation_error", "Entrada no válida", details)

    @app.exception_handler(HTTPException)
    def http_error(_: Request, exc: HTTPException):
        code = {401: "unauthorized", 404: "not_found", 405: "method_not_allowed"}
        return error(exc.status_code, code.get(exc.status_code, "http_error"),
                     str(exc.detail), headers=exc.headers)

    @app.exception_handler(Exception)
    def unexpected(_: Request, __):
        return error(500, "internal_error", "Error interno")

    @app.post("/sessions", status_code=201, response_model=SessionOut)
    def create_session(body: SessionCreate, student_id: str = Depends(student)):
        return service.create(student_id, body.course_id)

    @app.get("/sessions/{session_id}", response_model=SessionDetail)
    def get_session(session_id: UUID, student_id: str = Depends(student)):
        return service.get(student_id, str(session_id))

    sse_doc = {"description": "SSE. Eventos: token {text}; y al final done "
                              "{message_id, input_tokens, output_tokens} o error {error}.",
               "content": {"text/event-stream": {"schema": {"type": "string"}}}}

    @app.post("/sessions/{session_id}/messages", response_class=StreamingResponse,
              responses={200: sse_doc})
    async def send_message(session_id: UUID, body: MessageCreate,
                           student_id: str = Depends(student)):
        turn = service.start_turn(student_id, str(session_id), body.content)

        async def events():
            async for name, data in service.reply(*turn):
                yield f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

        return StreamingResponse(events(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    return app
