from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from server.app.db.session import get_db
from server.app.dependencies import require_role
from server.app.models.user import User
from server.app.models.document import Document, DocumentChunk
from server.app.models.chat import Conversation, Message
from server.app.models.feedback import Feedback
from server.app.models.analytics import RetrievalLog
from server.app.schemas.analytics import (
    OverviewAnalyticsResponse,
    FeedbackAnalyticsResponse,
    FeedbackSummaryItem,
    RetrievalAnalyticsResponse,
    RetrievalDiagnosticItem
)
from server.app.repositories.feedback_repository import FeedbackRepository

router = APIRouter(prefix="/admin/analytics", tags=["Admin Analytics"])

@router.get("/overview", response_model=OverviewAnalyticsResponse)
def get_analytics_overview(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    total_docs = db.query(Document).count()
    active_docs = db.query(Document).filter(Document.status == "READY").count()
    processing_docs = db.query(Document).filter(Document.status == "PROCESSING").count()
    failed_docs = db.query(Document).filter(Document.status == "FAILED").count()
    total_chunks = db.query(DocumentChunk).count()
    total_convs = db.query(Conversation).count()
    total_questions = db.query(Message).filter(Message.role == "user").count()

    # Unknown rate
    unknown_count = db.query(Message).filter(Message.role == "assistant", Message.status == "unknown").count()
    total_answers = db.query(Message).filter(Message.role == "assistant").count()
    unknown_rate = round((unknown_count / total_answers * 100), 2) if total_answers > 0 else 0.0

    # Avg Latency
    avg_latency = db.query(func.avg(RetrievalLog.latency_ms)).scalar() or 0.0

    return OverviewAnalyticsResponse(
        total_documents=total_docs,
        active_documents=active_docs,
        processing_documents=processing_docs,
        failed_documents=failed_docs,
        total_chunks=total_chunks,
        total_conversations=total_convs,
        total_questions=total_questions,
        unknown_rate_percentage=unknown_rate,
        avg_latency_ms=round(float(avg_latency), 2)
    )

@router.get("/feedback", response_model=FeedbackAnalyticsResponse)
def get_feedback_analytics(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    summary = FeedbackRepository.get_summary(db)
    negative_fbs = FeedbackRepository.list_negative_feedback(db, limit=15)

    recent_items = []
    for fb in negative_fbs:
        msg = fb.message
        sources_titles = []
        if msg and msg.sources:
            for s in msg.sources:
                if s.chunk and s.chunk.document:
                    sources_titles.append(s.chunk.document.title)

        recent_items.append(
            FeedbackSummaryItem(
                id=fb.id,
                message_id=fb.message_id,
                question=msg.content[:100] if msg else "Question unavailable",
                rating=fb.rating,
                comment=fb.comment,
                sources_used=list(set(sources_titles)),
                created_at=fb.created_at
            )
        )

    return FeedbackAnalyticsResponse(
        positive_count=summary["positive_count"],
        negative_count=summary["negative_count"],
        satisfaction_rate=summary["satisfaction_rate"],
        recent_feedback=recent_items
    )

@router.get("/retrieval", response_model=RetrievalAnalyticsResponse)
def get_retrieval_diagnostics(
    limit: int = 30,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    logs = db.query(RetrievalLog).order_by(RetrievalLog.created_at.desc()).limit(limit).all()
    diagnostics = [
        RetrievalDiagnosticItem(
            id=log.id,
            query=log.query,
            top_k=log.top_k,
            selected_count=log.selected_count,
            average_score=log.average_score,
            latency_ms=log.latency_ms,
            created_at=log.created_at
        )
        for log in logs
    ]
    return RetrievalAnalyticsResponse(diagnostics=diagnostics)
