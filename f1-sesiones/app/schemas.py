from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, StringConstraints


def _utc(d: datetime) -> datetime:  # SQLite pierde la zona horaria
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


UtcDatetime = Annotated[datetime, AfterValidator(_utc)]


class SessionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    course_id: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]


class MessageCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role: Literal["user", "assistant"]
    content: str
    status: Literal["pending", "complete", "interrupted", "error"]
    input_tokens: int
    output_tokens: int
    created_at: UtcDatetime


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    course_id: str
    created_at: UtcDatetime


class SessionDetail(SessionOut):
    messages: list[MessageOut]


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[dict]


class ErrorResponse(BaseModel):
    error: ErrorBody
