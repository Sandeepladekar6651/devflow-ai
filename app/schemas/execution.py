from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ExecutionResponse(BaseModel):
    id: UUID
    task_id: UUID
    attempt_number: int
    status: str
    started_at: datetime
    completed_at: datetime | None
    error_message: str | None

    model_config = ConfigDict(from_attributes=True)
