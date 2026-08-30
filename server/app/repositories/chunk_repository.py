import json
import math
from typing import List, Tuple, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text
from server.app.models.document import DocumentChunk, Document
from server.app.config import settings

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot_product = sum(a * b for a, b in zip(v1, v2))
    norm_v1 = math.sqrt(sum(a * a for a in v1))
    norm_v2 = math.sqrt(sum(b * b for b in v2))
    if norm_v1 == 0.0 or norm_v2 == 0.0:
        return 0.0
    return dot_product / (norm_v1 * norm_v2)

class ChunkRepository:
    @staticmethod
    def create_chunks(db: Session, chunks_data: List[Dict[str, Any]]) -> List[DocumentChunk]:
        db_chunks = []
        is_sqlite = settings.DATABASE_URL.startswith("sqlite")
        for item in chunks_data:
            embedding_val = item.get("embedding")
            # If SQLite, store as JSON string
            if is_sqlite and isinstance(embedding_val, (list, tuple)):
                embedding_val = json.dumps(embedding_val)
            
            chunk = DocumentChunk(
                document_id=item["document_id"],
                document_version_id=item.get("document_version_id"),
                chunk_index=item["chunk_index"],
                text=item["text"],
                page_number=item.get("page_number"),
                section_title=item.get("section_title"),
                token_count=item.get("token_count", 0),
                metadata_json=item.get("metadata", {}),
                embedding=embedding_val
            )
            db_chunks.append(chunk)
        
        db.bulk_save_objects(db_chunks)
        db.commit()
        return db_chunks

    @staticmethod
    def get_chunks_by_document(db: Session, document_id: str) -> List[DocumentChunk]:
        return db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).order_by(DocumentChunk.chunk_index.asc()).all()

    @staticmethod
    def delete_chunks_by_document(db: Session, document_id: str) -> None:
        db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).delete()
        db.commit()

    @staticmethod
    def search_similar_chunks(
        db: Session,
        query_embedding: List[float],
        top_k: int = 8,
        filters: Optional[Dict[str, Any]] = None,
        similarity_threshold: float = 0.35
    ) -> List[Tuple[DocumentChunk, float]]:
        """
        Searches for top-K chunks by vector similarity.
        Uses native pgvector `<=>` when connected to PostgreSQL.
        Uses in-memory cosine similarity calculation when running on SQLite.
        """
        filters = filters or {}
        department = filters.get("department")
        category = filters.get("category")
        academic_year = filters.get("academic_year")

        is_sqlite = settings.DATABASE_URL.startswith("sqlite")

        if not is_sqlite:
            # Native pgvector SQL query
            where_clauses = ["d.status = 'READY'"]
            params: Dict[str, Any] = {
                "query_vec": str(query_embedding),
                "top_k": top_k,
                "min_sim": similarity_threshold
            }

            if department:
                where_clauses.append("d.department = :department")
                params["department"] = department
            if category:
                where_clauses.append("d.category = :category")
                params["category"] = category
            if academic_year:
                where_clauses.append("d.academic_year = :academic_year")
                params["academic_year"] = academic_year

            where_sql = " AND ".join(where_clauses)
            sql = f"""
                SELECT c.id, (1 - (c.embedding <=> cast(:query_vec as vector))) AS score
                FROM document_chunks c
                JOIN documents d ON c.document_id = d.id
                WHERE {where_sql}
                AND (1 - (c.embedding <=> cast(:query_vec as vector))) >= :min_sim
                ORDER BY c.embedding <=> cast(:query_vec as vector) ASC
                LIMIT :top_k;
            """
            try:
                results = db.execute(text(sql), params).fetchall()
                chunk_scores = {row[0]: float(row[1]) for row in results}
                if not chunk_scores:
                    return []
                chunks = db.query(DocumentChunk).filter(DocumentChunk.id.in_(chunk_scores.keys())).all()
                # Maintain ordered results by score descending
                chunks_with_scores = [(c, chunk_scores[c.id]) for c in chunks if c.id in chunk_scores]
                chunks_with_scores.sort(key=lambda x: x[1], reverse=True)
                return chunks_with_scores
            except Exception as e:
                db.rollback()
                print(f"[pgvector search error, falling back to python calculation]: {e}")
                # Fall back to python calculation if pgvector query fails

        # SQLite / Local Python calculation
        query = db.query(DocumentChunk).join(Document, DocumentChunk.document_id == Document.id).filter(Document.status == "READY")
        if department:
            query = query.filter(Document.department == department)
        if category:
            query = query.filter(Document.category == category)
        if academic_year:
            query = query.filter(Document.academic_year == academic_year)

        candidate_chunks = query.all()
        scored_candidates: List[Tuple[DocumentChunk, float]] = []

        for chunk in candidate_chunks:
            if not chunk.embedding:
                continue
            emb = chunk.embedding
            if isinstance(emb, str):
                try:
                    emb = json.loads(emb)
                except Exception:
                    continue
            sim = cosine_similarity(query_embedding, emb)
            if sim >= similarity_threshold:
                scored_candidates.append((chunk, round(sim, 4)))

        scored_candidates.sort(key=lambda x: x[1], reverse=True)
        return scored_candidates[:top_k]
