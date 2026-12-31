from typing import Any

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    message: str
    details: Any = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail
