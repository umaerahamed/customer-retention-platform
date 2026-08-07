from typing import Any
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    status: str = "error"
    message: str
    details: str | dict[str, Any] | list[Any]
    timestamp: str
    request_id: str
