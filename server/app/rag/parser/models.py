from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class ExtractedSection(BaseModel):
    title: Optional[str] = None
    content: str
    page_number: Optional[int] = None

class ExtractedDocument(BaseModel):
    title: str
    sections: List[ExtractedSection] = []
    full_text: str
    metadata: Dict[str, Any] = {}
