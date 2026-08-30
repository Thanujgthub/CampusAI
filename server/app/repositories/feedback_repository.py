from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from server.app.models.feedback import Feedback
from server.app.models.chat import Message, Conversation

class FeedbackRepository:
    @staticmethod
    def create_or_update(db: Session, message_id: str, user_id: str, rating: str, comment: Optional[str] = None) -> Feedback:
        existing = db.query(Feedback).filter(Feedback.message_id == message_id).first()
        if existing:
            existing.rating = rating
            existing.comment = comment
            db.commit()
            db.refresh(existing)
            return existing

        fb = Feedback(
            message_id=message_id,
            user_id=user_id,
            rating=rating,
            comment=comment,
            created_at=datetime.utcnow()
        )
        db.add(fb)
        db.commit()
        db.refresh(fb)
        return fb

    @staticmethod
    def delete_by_message(db: Session, message_id: str, user_id: str) -> bool:
        fb = db.query(Feedback).filter(Feedback.message_id == message_id, Feedback.user_id == user_id).first()
        if fb:
            db.delete(fb)
            db.commit()
            return True
        return False

    @staticmethod
    def get_summary(db: Session) -> Dict[str, Any]:
        pos = db.query(Feedback).filter(Feedback.rating == "positive").count()
        neg = db.query(Feedback).filter(Feedback.rating == "negative").count()
        total = pos + neg
        rate = round((pos / total * 100), 1) if total > 0 else 100.0
        return {
            "positive_count": pos,
            "negative_count": neg,
            "satisfaction_rate": rate
        }

    @staticmethod
    def list_negative_feedback(db: Session, limit: int = 20) -> List[Feedback]:
        return db.query(Feedback).filter(Feedback.rating == "negative").order_by(Feedback.created_at.desc()).limit(limit).all()
