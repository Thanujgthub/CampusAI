import logging
from sqlalchemy.orm import Session
from server.app.db.session import SessionLocal
from server.app.repositories.document_repository import DocumentRepository
from server.app.repositories.chunk_repository import ChunkRepository
from server.app.rag.parser.factory import ParserFactory
from server.app.rag.chunking.chunker import TextChunker
from server.app.rag.embeddings.service import get_embedding_service
from server.app.services.storage_service import StorageService

logger = logging.getLogger("campusai.ingestion")

class IngestionService:
    @staticmethod
    def process_document(document_id: str) -> bool:
        """
        Executes the complete document ingestion pipeline:
        Parse -> Clean -> Chunk -> Embed -> Store Vectors -> Mark READY
        """
        db: Session = SessionLocal()
        try:
            doc = DocumentRepository.get_by_id(db, document_id)
            if not doc:
                logger.error(f"Document {document_id} not found for processing")
                return False

            DocumentRepository.update_status(db, document_id, "PROCESSING")
            file_path = StorageService.get_file_path(doc.storage_key)

            # 1. Parse & Clean
            logger.info(f"Parsing document {document_id}: {doc.original_filename}")
            extracted_doc = ParserFactory.parse_file(file_path, title=doc.title)

            # 2. Chunking
            chunker = TextChunker(target_chunk_size=750, chunk_overlap=100)
            chunks_data = chunker.chunk_document(extracted_doc, document_id=doc.id)

            if not chunks_data:
                DocumentRepository.update_status(db, document_id, "FAILED", error_message="No readable text extracted from document")
                return False

            # 3. Embeddings
            logger.info(f"Generating embeddings for {len(chunks_data)} chunks (doc {document_id})")
            embedder = get_embedding_service()
            chunk_texts = [
                f"{doc.title} - {c.get('section_title') or ''}\n{c['text']}"
                for c in chunks_data
            ]
            vectors = embedder.embed_documents(chunk_texts)

            for i, vec in enumerate(vectors):
                chunks_data[i]["embedding"] = vec

            # 4. Clean previous chunks if re-processing
            ChunkRepository.delete_chunks_by_document(db, document_id)

            # 5. Persist Chunks + Vectors
            ChunkRepository.create_chunks(db, chunks_data)

            # 6. Mark Document READY
            DocumentRepository.update_status(
                db,
                document_id=document_id,
                status="READY",
                chunk_count=len(chunks_data),
                error_message=None
            )
            logger.info(f"Document {document_id} successfully processed into {len(chunks_data)} searchable chunks!")
            return True

        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}", exc_info=True)
            DocumentRepository.update_status(db, document_id, "FAILED", error_message=str(e)[:500])
            return False
        finally:
            db.close()
