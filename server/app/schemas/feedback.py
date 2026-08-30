from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from enum import Enum

class FeedbackRating(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"

class FeedbackRequest(BaseModel):
    rating: FeedbackRating
    comment: Optional[str] = Field(None, max_length=500)

class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    message_id: str
    user_id: str
    rating: FeedbackRating
    comment: Optional[str] = None
    created_at: Optional[datetime] = None
