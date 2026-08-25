import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Severity = Literal["SEV-1", "SEV-2", "SEV-3", "SEV-4"]
IncidentStatus = Literal["OPEN", "INVESTIGATING", "RESOLVED"]


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=1)
    service: str = Field(min_length=1, max_length=100)
    severity: Severity


class IncidentUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=255,
    )
    description: str | None = Field(default=None, min_length=1)
    service: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    severity: Severity | None = None
    status: IncidentStatus | None = None


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    service: str
    severity: str
    status: str
    created_at: datetime
    updated_at: datetime
