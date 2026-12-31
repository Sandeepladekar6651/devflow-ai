from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class TaskCreateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=3, max_length=120)
    description: str = Field(min_length=10, max_length=2000)
    repository_url: HttpUrl
    issue_url: HttpUrl | None = None


class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: str
    repository_url: HttpUrl
    issue_url: HttpUrl | None = None
    status: Literal["pending", "analyzing", "completed", "failed"]
    created_at: datetime


class TaskStatusUpdate(BaseModel):
    status: Literal["pending", "analyzing", "completed", "failed"]
