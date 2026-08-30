from typing import Tuple, List, Optional
from server.app.models.document import DocumentChunk
from server.app.schemas.chat import SourceItem
from server.app.config import settings

class UnknownQuestionHandler:
    FALLBACK_RESPONSE = (
        "I could not find information regarding this question in the official college knowledge base. "
        "To ensure you receive accurate details, please verify your question or reach out to the "
        "relevant college department or student administration office."
    )

    @classmethod
    def should_trigger_unknown(
        cls,
        chunks: List[DocumentChunk],
        sources: List[SourceItem]
    ) -> bool:
        if not chunks or not sources:
            return True
        
        # Check if the highest similarity score meets the threshold
        max_score = max((s.relevance_score or 0.0) for s in sources)
        if max_score < settings.SIMILARITY_THRESHOLD:
            return True

        return False

    @classmethod
    def get_unknown_answer(cls, question: str) -> str:
        return cls.FALLBACK_RESPONSE
