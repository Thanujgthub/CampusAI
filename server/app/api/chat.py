from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from server.app.db.session import get_db
from server.app.dependencies import get_current_user
from server.app.models.user import User
from server.app.schemas.chat import ChatRequest, MessageResponse
from server.app.schemas.feedback import FeedbackRequest, FeedbackResponse
from server.app.services.chat_service import ChatService
from server.app.repositories.feedback_repository import FeedbackRepository

router = APIRouter(tags=["Chat"])

@router.post("/chat")
def chat_endpoint(
    request: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    if request.stream:
        return StreamingResponse(
            ChatService.stream_chat_message(db=db, user=user, request=request),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    
    result = ChatService.process_chat_message(db=db, user=user, request=request)
    return result

@router.post("/messages/{message_id}/feedback", response_model=FeedbackResponse)
def submit_feedback(
    message_id: str,
    request: FeedbackRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    fb = FeedbackRepository.create_or_update(
        db=db,
        message_id=message_id,
        user_id=user.id,
        rating=request.rating.value,
        comment=request.comment
    )
    return FeedbackResponse(
        id=fb.id,
        message_id=fb.message_id,
        user_id=fb.user_id,
        rating=fb.rating,
        comment=fb.comment,
        created_at=fb.created_at
    )

@router.delete("/messages/{message_id}/feedback")
def remove_feedback(
    message_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    deleted = FeedbackRepository.delete_by_message(db, message_id, user.id)
    return {"success": deleted}
