
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


AutomationTrigger = Literal[
    "LEAD_SEM_RESPOSTA",
]

AutomationStatus = Literal[
    "DRAFT",
    "ACTIVE",
    "PAUSED",
    "DISABLED",
]


class AutomationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    trigger: AutomationTrigger
    wait_time: int = Field(gt=0)
    max_attempts: int = Field(ge=1)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty")

        return value


class AutomationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    trigger: AutomationTrigger | None = None
    status: AutomationStatus | None = None
    wait_time: int | None = Field(default=None, gt=0)
    max_attempts: int | None = Field(default=None, ge=1)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError("Name cannot be empty")

        return value


class AutomationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    name: str
    trigger: AutomationTrigger
    status: AutomationStatus
    wait_time: int
    max_attempts: int
    created_at: datetime
    updated_at: datetime
