from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field


class FederatedEvent(BaseModel):
    """Pydantic contract matching contracts/events/event-envelope.schema.json (Section 8.4)."""

    event_id: str
    event_type: str
    schema_version: int = Field(ge=1)
    citizen_ref: str
    source_institution_id: str
    source_record_id: str
    record_version: int = Field(ge=1)
    occurred_at: datetime
    verification_status: Literal["VERIFIED", "SELF_REPORTED", "PENDING_REVIEW", "CONFLICTED"]
    payload: dict[str, Any]
