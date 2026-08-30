from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class OverviewAnalyticsResponse(BaseModel):
    total_documents: int
    active_documents: int
    processing_documents: int
    failed_documents: int
    total_chunks: int
    total_conversations: int
    total_questions: int
    unknown_rate_percentage: float
    avg_latency_ms: float

class FeedbackSummaryItem(BaseModel):
    id: str
    message_id: str
    question: Optional[str] = None
    rating: str
    comment: Optional[str] = None
    sources_used: List[str] = []
    created_at: Optional[datetime] = None

class FeedbackAnalyticsResponse(BaseModel):
    positive_count: int
    negative_count: int
    satisfaction_rate: float
    recent_feedback: List[FeedbackSummaryItem] = []

class RetrievalDiagnosticItem(BaseModel):
    id: str
    query: str
    top_k: int
    selected_count: int
    average_score: float
    latency_ms: float
    created_at: Optional[datetime] = None

class RetrievalAnalyticsResponse(BaseModel):
    diagnostics: List[RetrievalDiagnosticItem] = []
