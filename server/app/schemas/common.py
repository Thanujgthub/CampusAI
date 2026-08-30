from pydantic import BaseModel, Field
from typing import Optional, Any

class ErrorDetail(BaseModel):
    code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable error explanation")
    request_id: Optional[str] = Field(None, description="Request tracing ID")

class APIErrorResponse(BaseModel):
    error: ErrorDetail

class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str
    database: str
    llm_provider: str
    embedding_provider: str
