from typing import List
from openai import OpenAI
from server.app.rag.embeddings.base import BaseEmbeddingService
from server.app.config import settings

class OpenAIEmbeddingService(BaseEmbeddingService):
    def __init__(self, api_key: str = None, model: str = None):
        self._api_key = api_key or settings.EMBEDDING_API_KEY or settings.LLM_API_KEY
        self._model = model or settings.EMBEDDING_MODEL or "text-embedding-3-small"
        self._client = OpenAI(api_key=self._api_key) if self._api_key else None

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if not texts or not self._client:
            return []
        
        response = self._client.embeddings.create(
            input=texts,
            model=self._model
        )
        return [item.embedding for item in response.data]

    def embed_query(self, text: str) -> List[float]:
        if not self._client:
            return []
        response = self._client.embeddings.create(
            input=[text],
            model=self._model
        )
        return response.data[0].embedding

    def model_name(self) -> str:
        return self._model

    def dimensions(self) -> int:
        return 1536 if "3-small" in self._model or "ada-002" in self._model else settings.VECTOR_DIMENSIONS
