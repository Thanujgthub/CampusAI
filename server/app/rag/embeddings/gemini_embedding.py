import os
from typing import List
import google.generativeai as genai
from server.app.rag.embeddings.base import BaseEmbeddingService
from server.app.config import settings

class GeminiEmbeddingService(BaseEmbeddingService):
    def __init__(self, api_key: str = None, model: str = None):
        self._api_key = api_key or settings.EMBEDDING_API_KEY or settings.LLM_API_KEY
        self._model = model or settings.EMBEDDING_MODEL or "models/text-embedding-004"
        if not self._model.startswith("models/"):
            self._model = f"models/{self._model}"
        
        if self._api_key:
            genai.configure(api_key=self._api_key)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        
        # Process in batches of 20 to avoid payload limits
        results = []
        batch_size = 20
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = genai.embed_content(
                model=self._model,
                content=batch,
                task_type="retrieval_document",
                output_dimensionality=settings.VECTOR_DIMENSIONS
            )
            embeddings = response.get("embedding", [])
            results.extend(embeddings)
        return results

    def embed_query(self, text: str) -> List[float]:
        response = genai.embed_content(
            model=self._model,
            content=text,
            task_type="retrieval_query",
            output_dimensionality=settings.VECTOR_DIMENSIONS
        )
        return response.get("embedding", [])

    def model_name(self) -> str:
        return self._model

    def dimensions(self) -> int:
        return settings.VECTOR_DIMENSIONS
