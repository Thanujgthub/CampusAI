import os
from typing import Optional
from pypdf import PdfReader
from server.app.rag.parser.models import ExtractedDocument, ExtractedSection
from server.app.rag.parser.cleaner import TextCleaner

class PDFParser:
    @staticmethod
    def parse(file_path: str, title: Optional[str] = None) -> ExtractedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        reader = PdfReader(file_path)
        doc_title = title or os.path.basename(file_path)
        sections = []
        full_text_parts = []

        for page_idx, page in enumerate(reader.pages):
            raw_text = page.extract_text() or ""
            cleaned = TextCleaner.clean_text(raw_text)
            if cleaned:
                sections.append(
                    ExtractedSection(
                        title=f"Page {page_idx + 1}",
                        content=cleaned,
                        page_number=page_idx + 1
                    )
                )
                full_text_parts.append(cleaned)

        return ExtractedDocument(
            title=doc_title,
            sections=sections,
            full_text="\n\n".join(full_text_parts),
            metadata={"total_pages": len(reader.pages)}
        )
