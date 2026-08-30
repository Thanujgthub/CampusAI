from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime
from server.app.models.document import Document, DocumentVersion

class DocumentRepository:
    @staticmethod
    def get_by_id(db: Session, document_id: str) -> Optional[Document]:
        return db.query(Document).filter(Document.id == document_id).first()

    @staticmethod
    def get_by_content_hash(db: Session, content_hash: str) -> Optional[Document]:
        return db.query(Document).filter(Document.content_hash == content_hash).first()

    @staticmethod
    def create(
        db: Session,
        title: str,
        original_filename: str,
        mime_type: str,
        file_size: int,
        storage_key: str,
        content_hash: str,
        category: Optional[str] = None,
        department: Optional[str] = None,
        academic_year: Optional[str] = None,
        uploaded_by: Optional[str] = None,
        status: str = "UPLOADED"
    ) -> Document:
        doc = Document(
            title=title,
            original_filename=original_filename,
            mime_type=mime_type,
            file_size=file_size,
            storage_key=storage_key,
            content_hash=content_hash,
            category=category,
            department=department,
            academic_year=academic_year,
            status=status,
            uploaded_by=uploaded_by,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        return doc

    @staticmethod
    def list_documents(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        department: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Document]:
        query = db.query(Document)
        if department:
            query = query.filter(Document.department == department)
        if category:
            query = query.filter(Document.category == category)
        if status:
            query = query.filter(Document.status == status)
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    Document.title.ilike(search_pattern),
                    Document.original_filename.ilike(search_pattern)
                )
            )
        return query.order_by(Document.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def update_status(db: Session, document_id: str, status: str, error_message: Optional[str] = None, chunk_count: Optional[int] = None) -> Optional[Document]:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if doc:
            doc.status = status
            doc.updated_at = datetime.utcnow()
            if error_message is not None:
                doc.error_message = error_message
            if chunk_count is not None:
                doc.chunk_count = chunk_count
            db.commit()
            db.refresh(doc)
        return doc

    @staticmethod
    def delete(db: Session, document_id: str) -> bool:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if doc:
            db.delete(doc)
            db.commit()
            return True
        return False
