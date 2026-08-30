import time
from typing import List, Tuple, Dict, Any, Optional
from sqlalchemy.orm import Session
from server.app.models.document import DocumentChunk, Document
from server.app.schemas.chat import SourceItem
from server.app.repositories.chunk_repository import ChunkRepository
from server.app.repositories.document_repository import DocumentRepository
from server.app.rag.embeddings.service import get_embedding_service
from server.app.config import settings

class RetrievalService:
    @staticmethod
    def retrieve(
        db: Session,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = None,
        similarity_threshold: float = None
    ) -> Tuple[List[DocumentChunk], List[SourceItem], float]:
        """
        Executes query embedding and similarity search.
        Returns: (chunks, source_items, retrieval_latency_ms)
        """
        start_time = time.time()
        k = top_k or settings.TOP_K
        threshold = similarity_threshold or settings.SIMILARITY_THRESHOLD

        # 1. Query Embedding
        embedder = get_embedding_service()
        query_vec = embedder.embed_query(query)

        # 2. Vector search
        scored_chunks = ChunkRepository.search_similar_chunks(
            db=db,
            query_embedding=query_vec,
            top_k=k,
            filters=filters,
            similarity_threshold=threshold
        )

        latency_ms = round((time.time() - start_time) * 1000, 2)

        # 3. Format Source Items
        chunks = []
        source_items = []
        
        # Cache document titles to avoid repeated queries
        doc_titles = {}

        for idx, (chunk, score) in enumerate(scored_chunks):
            chunks.append(chunk)
            if chunk.document_id not in doc_titles:
                doc = DocumentRepository.get_by_id(db, chunk.document_id)
                doc_titles[chunk.document_id] = doc.title if doc else "College Document"

            doc_title = doc_titles[chunk.document_id]
            source_items.append(
                SourceItem(
                    source_id=f"src_{idx + 1}",
                    document_id=chunk.document_id,
                    document_title=doc_title,
                    page=chunk.page_number,
                    section=chunk.section_title or "General",
                    excerpt=chunk.text[:300] + ("..." if len(chunk.text) > 300 else ""),
                    relevance_score=score
                )
            )

        return chunks, source_items, latency_ms
