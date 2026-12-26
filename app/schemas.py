from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


class EventIn(BaseModel):
    event_id: str = Field(..., min_length=1, max_length=128)
    external_user_id: str = Field(..., min_length=1, max_length=128)
    event_name: str = Field(..., min_length=1, max_length=100)
    occurred_at: datetime
    properties: dict[str, Any] = Field(default_factory=dict)

    @field_validator("event_id", "external_user_id", "event_name")
    @classmethod
    def strip_text(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned


class EventBatchIn(BaseModel):
    events: list[EventIn] = Field(..., min_length=1, max_length=1000)


class IngestResponse(BaseModel):
    received: int
    inserted: int
    duplicates_ignored: int


