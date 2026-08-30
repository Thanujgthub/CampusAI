from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from server.app.db.session import get_db
from server.app.dependencies import get_current_user
from server.app.models.user import User
from server.app.models.document import Document
from server.app.schemas.chat import (
    ConversationResponse,
    ConversationCreateRequest,
    MessageResponse,
    SourceItem
)
from server.app.repositories.conversation_repository import ConversationRepository
from server.app.repositories.document_repository import DocumentRepository
from server.app.utils.exceptions import NotFoundException

router = APIRouter(prefix="/conversations", tags=["Conversations"])

@router.get("", response_model=List[ConversationResponse])
def list_conversations(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return ConversationRepository.list_conversations(db, user.id, skip, limit)

@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def create_conversation(
    request: ConversationCreateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return ConversationRepository.create_conversation(db, user.id, title=request.title or "New Conversation")

@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation_details(
    conversation_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    conv = ConversationRepository.get_conversation(db, conversation_id, user.id)
    if not conv:
        raise NotFoundException(code="CONVERSATION_NOT_FOUND", message="Conversation not found")

    messages_data = []
    for msg in conv.messages:
        sources_list = []
        for src in msg.sources:
            doc = DocumentRepository.get_by_id(db, src.chunk.document_id) if src.chunk else None
            sources_list.append(
                SourceItem(
                    source_id=f"src_{src.source_order}",
                    document_id=src.chunk.document_id if src.chunk else "unknown",
                    document_title=doc.title if doc else "College Document",
                    page=src.chunk.page_number if src.chunk else None,
                    section=src.chunk.section_title if src.chunk else None,
                    excerpt=src.excerpt,
                    relevance_score=src.relevance_score
                )
            )

        messages_data.append(
            MessageResponse(
                id=msg.id,
                conversation_id=msg.conversation_id,
                role=msg.role,
                content=msg.content,
                model=msg.model,
                status=msg.status,
                sources=sources_list,
                created_at=msg.created_at
            )
        )

    return ConversationResponse(
        id=conv.id,
        title=conv.title,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        messages=messages_data
    )

@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    deleted = ConversationRepository.delete_conversation(db, conversation_id, user.id)
    if not deleted:
        raise NotFoundException(code="CONVERSATION_NOT_FOUND", message="Conversation not found")
    return {"message": "Conversation deleted successfully"}
