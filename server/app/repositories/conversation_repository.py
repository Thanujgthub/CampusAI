from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
from server.app.models.chat import Conversation, Message, MessageSource

class ConversationRepository:
    @staticmethod
    def create_conversation(db: Session, user_id: str, title: str = "New Conversation") -> Conversation:
        conv = Conversation(
            user_id=user_id,
            title=title,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)
        return conv

    @staticmethod
    def get_conversation(db: Session, conversation_id: str, user_id: Optional[str] = None) -> Optional[Conversation]:
        query = db.query(Conversation).filter(Conversation.id == conversation_id)
        if user_id:
            query = query.filter(Conversation.user_id == user_id)
        return query.first()

    @staticmethod
    def list_conversations(db: Session, user_id: str, skip: int = 0, limit: int = 50) -> List[Conversation]:
        return db.query(Conversation).filter(Conversation.user_id == user_id).order_by(Conversation.updated_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def delete_conversation(db: Session, conversation_id: str, user_id: str) -> bool:
        conv = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id).first()
        if conv:
            db.delete(conv)
            db.commit()
            return True
        return False

    @staticmethod
    def update_title(db: Session, conversation_id: str, title: str) -> None:
        conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if conv:
            conv.title = title
            conv.updated_at = datetime.utcnow()
            db.commit()

    @staticmethod
    def create_message(
        db: Session,
        conversation_id: str,
        role: str,
        content: str,
        model: Optional[str] = None,
        status: str = "completed"
    ) -> Message:
        msg = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            model=model,
            status=status,
            created_at=datetime.utcnow()
        )
        db.add(msg)
        # Update parent conversation updated_at
        conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if conv:
            conv.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(msg)
        return msg

    @staticmethod
    def add_message_sources(db: Session, message_id: str, sources_data: List[Dict[str, Any]]) -> List[MessageSource]:
        db_sources = []
        for idx, src in enumerate(sources_data):
            source_obj = MessageSource(
                message_id=message_id,
                chunk_id=src["chunk_id"],
                source_order=idx + 1,
                relevance_score=src.get("relevance_score", 0.0),
                excerpt=src.get("excerpt", "")[:500],
                created_at=datetime.utcnow()
            )
            db.add(source_obj)
            db_sources.append(source_obj)
        db.commit()
        return db_sources
