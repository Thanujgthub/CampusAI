from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime

class SourceItem(BaseModel):
    source_id: str
    document_id: str
    document_title: str
    page: Optional[int] = None
    section: Optional[str] = None
    excerpt: str
    relevance_score: Optional[float] = None

class ChatFilters(BaseModel):
    department: Optional[str] = None
    category: Optional[str] = None
    academic_year: Optional[str] = None

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str = Field(..., min_length=1)
    filters: Optional[ChatFilters] = None
    stream: bool = False

class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    conversation_id: str
    role: str
    content: str
    model: Optional[str] = None
    status: Optional[str] = None
    sources: List[SourceItem] = []
    created_at: Optional[datetime] = None

class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    messages: Optional[List[MessageResponse]] = None

class ConversationCreateRequest(BaseModel):
    title: Optional[str] = "New Conversation"
