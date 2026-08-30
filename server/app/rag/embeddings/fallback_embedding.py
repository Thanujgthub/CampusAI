import math
import hashlib
import re
from typing import List
from collections import Counter
from server.app.rag.embeddings.base import BaseEmbeddingService
from server.app.config import settings

STOP_WORDS = {
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are', 'aren',
    'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by',
    'can', 'could', 'did', 'do', 'does', 'doing', 'down', 'during', 'each', 'few', 'for', 'from',
    'further', 'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers', 'herself', 'him', 'himself',
    'his', 'how', 'i', 'if', 'in', 'into', 'is', 'it', 'its', 'itself', 'just', 'me', 'more', 'most',
    'my', 'myself', 'no', 'nor', 'not', 'now', 'of', 'off', 'on', 'once', 'only', 'or', 'other',
    'our', 'ours', 'ourselves', 'out', 'over', 'own', 'same', 'should', 'so', 'some', 'such', 'than',
    'that', 'the', 'their', 'theirs', 'them', 'themselves', 'then', 'there', 'these', 'they', 'this',
    'those', 'through', 'to', 'too', 'under', 'until', 'up', 'very', 'was', 'we', 'were', 'what',
    'when', 'where', 'which', 'while', 'who', 'whom', 'why', 'with', 'you', 'your', 'yours',
    'student', 'students', 'college', 'university', 'campus'
}

def stem_word(w: str) -> str:
    """Fast rule-based English stemmer for high-precision college query matching."""
    if w.startswith("exam"):
        return "exam"
    for suffix in ('ations', 'ation', 'ings', 'ing', 'ments', 'ment', 'ies', 'es', 'ed', 's', 'al'):
        if len(w) > len(suffix) + 3 and w.endswith(suffix):
            return w[:-len(suffix)]
    return w

class FallbackEmbeddingService(BaseEmbeddingService):
    """
    Deterministic stem-aware token-frequency embedding service.
    Produces high cosine similarity for overlapping keywords and semantic concepts
    without requiring external network calls or paid API keys.
    """
    def __init__(self, dimensions: int = None):
        self._dimensions = dimensions or settings.VECTOR_DIMENSIONS

    def _hash_vector(self, text: str) -> List[float]:
        vec = [0.0] * self._dimensions
        words = re.findall(r"\b[a-zA-Z0-9_\-]{2,}\b", text.lower())
        if not words:
            return vec

        content_words = [w for w in words if w not in STOP_WORDS]
        if not content_words:
            content_words = words

        counts = Counter(content_words)
        for word, cnt in counts.items():
            # Hash full word
            hw = int(hashlib.md5(f"w_{word}".encode("utf-8")).hexdigest(), 16) % self._dimensions
            vec[hw] += float(cnt) * 3.0

            # Hash stem
            st = stem_word(word)
            if st != word:
                hs = int(hashlib.md5(f"st_{st}".encode("utf-8")).hexdigest(), 16) % self._dimensions
                vec[hs] += float(cnt) * 3.0

        # L2 Normalize
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 0.0:
            vec = [round(x / norm, 6) for x in vec]
        return vec

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._hash_vector(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._hash_vector(text)

    def model_name(self) -> str:
        return "fallback-stemmed-embedder"

    def dimensions(self) -> int:
        return self._dimensions
