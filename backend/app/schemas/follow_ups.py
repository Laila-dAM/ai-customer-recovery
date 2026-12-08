
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


FollowUpStatus = Literal[
    "PENDING",
    "SCHEDULED",
    "SENDING",
    "SENT",
    "RESPONDED",
    "CANCELLED",
    "FAILED",
]


class FollowUpCreate(BaseModel):
    automation_id: int = Field(gt=0)
    lead_id: int = Field(gt=0)
    conversation_id: int = Field(gt=0)
    attempt: int = Field(ge=1)
    scheduled_at: datetime


class FollowUpUpdate(BaseModel):
    scheduled_at: datetime | None = None
    status: Literal["CANCELLED"] | None = None


class FollowUpResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    automation_id: int
    lead_id: int
    conversation_id: int
    attempt: int
    scheduled_at: datetime
    sent_at: datetime | None
    status: FollowUpStatus
    created_at: datetime
