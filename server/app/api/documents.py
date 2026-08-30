from typing import Optional, List
from fastapi import APIRouter, Depends, UploadFile, File, Form, BackgroundTasks, status
from sqlalchemy.orm import Session
from server.app.db.session import get_db
from server.app.dependencies import require_role
from server.app.models.user import User
from server.app.schemas.document import DocumentResponse, DocumentDetailResponse, ChunkResponse
from server.app.repositories.document_repository import DocumentRepository
from server.app.repositories.chunk_repository import ChunkRepository
from server.app.services.storage_service import StorageService
from server.app.services.ingestion_service import IngestionService
from server.app.utils.exceptions import NotFoundException, AppException

router = APIRouter(prefix="/admin/documents", tags=["Admin Documents"])

@router.get("", response_model=List[DocumentResponse])
def list_documents(
    skip: int = 0,
    limit: int = 50,
    department: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    return DocumentRepository.list_documents(
        db=db,
        skip=skip,
        limit=limit,
        department=department,
        category=category,
        status=status,
        search=search
    )

@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    department: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    academic_year: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    # Save original file
    file_path, content_hash, file_size, storage_key = StorageService.save_file(file)

    # Check for duplicate
    existing = DocumentRepository.get_by_content_hash(db, content_hash)
    if existing:
        return existing

    doc_title = title or file.filename
    doc = DocumentRepository.create(
        db=db,
        title=doc_title,
        original_filename=file.filename or "unknown",
        mime_type=file.content_type or "application/octet-stream",
        file_size=file_size,
        storage_key=storage_key,
        content_hash=content_hash,
        category=category,
        department=department,
        academic_year=academic_year,
        uploaded_by=admin.id,
        status="UPLOADED"
    )

    # Run ingestion pipeline in background
    background_tasks.add_task(IngestionService.process_document, doc.id)

    return doc

@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document_detail(
    document_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    doc = DocumentRepository.get_by_id(db, document_id)
    if not doc:
        raise NotFoundException(code="DOCUMENT_NOT_FOUND", message="Document not found")

    chunks = ChunkRepository.get_chunks_by_document(db, document_id)
    return DocumentDetailResponse(
        id=doc.id,
        title=doc.title,
        original_filename=doc.original_filename,
        mime_type=doc.mime_type,
        file_size=doc.file_size,
        category=doc.category,
        department=doc.department,
        academic_year=doc.academic_year,
        status=doc.status,
        chunk_count=doc.chunk_count,
        uploaded_by=doc.uploaded_by,
        error_message=doc.error_message,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
        chunks=[ChunkResponse.model_validate(c) for c in chunks]
    )

@router.post("/{document_id}/process", response_model=DocumentResponse)
def reprocess_document(
    document_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    doc = DocumentRepository.get_by_id(db, document_id)
    if not doc:
        raise NotFoundException(code="DOCUMENT_NOT_FOUND", message="Document not found")

    background_tasks.add_task(IngestionService.process_document, doc.id)
    doc.status = "PROCESSING"
    db.commit()
    db.refresh(doc)
    return doc

@router.post("/{document_id}/activate", response_model=DocumentResponse)
def activate_document(
    document_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    doc = DocumentRepository.update_status(db, document_id, "READY")
    if not doc:
        raise NotFoundException(code="DOCUMENT_NOT_FOUND", message="Document not found")
    return doc

@router.post("/{document_id}/archive", response_model=DocumentResponse)
def archive_document(
    document_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    doc = DocumentRepository.update_status(db, document_id, "ARCHIVED")
    if not doc:
        raise NotFoundException(code="DOCUMENT_NOT_FOUND", message="Document not found")
    return doc

@router.delete("/{document_id}")
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(["admin"]))
):
    ChunkRepository.delete_chunks_by_document(db, document_id)
    deleted = DocumentRepository.delete(db, document_id)
    if not deleted:
        raise NotFoundException(code="DOCUMENT_NOT_FOUND", message="Document not found")
    return {"message": "Document and associated vector chunks deleted successfully"}
