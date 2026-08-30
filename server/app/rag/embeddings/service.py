from server.app.config import settings
from server.app.rag.embeddings.base import BaseEmbeddingService
from server.app.rag.embeddings.gemini_embedding import GeminiEmbeddingService
from server.app.rag.embeddings.openai_embedding import OpenAIEmbeddingService
from server.app.rag.embeddings.fallback_embedding import FallbackEmbeddingService

def get_embedding_service() -> BaseEmbeddingService:
    provider = settings.EMBEDDING_PROVIDER.lower()
    api_key = settings.EMBEDDING_API_KEY or settings.LLM_API_KEY

    if provider == "gemini" and api_key:
        try:
            return GeminiEmbeddingService(api_key=api_key)
        except Exception as e:
            print(f"[Warning] Failed to initialize GeminiEmbeddingService: {e}. Using fallback.")
            return FallbackEmbeddingService()
    elif provider == "openai" and api_key:
        try:
            return OpenAIEmbeddingService(api_key=api_key)
        except Exception as e:
            print(f"[Warning] Failed to initialize OpenAIEmbeddingService: {e}. Using fallback.")
            return FallbackEmbeddingService()
    
    # Graceful zero-setup fallback
    return FallbackEmbeddingService()
