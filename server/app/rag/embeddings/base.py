from abc import ABC, abstractmethod
from typing import List

class BaseEmbeddingService(ABC):
    @abstractmethod
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Generates embedding vectors for a list of document chunks."""
        pass

    @abstractmethod
    def embed_query(self, text: str) -> List[float]:
        """Generates an embedding vector for a user query."""
        pass

    @abstractmethod
    def model_name(self) -> str:
        """Returns the identifier of the embedding model."""
        pass

    @abstractmethod
    def dimensions(self) -> int:
        """Returns vector dimension size."""
        pass
