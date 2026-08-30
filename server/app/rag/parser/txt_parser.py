import os
from typing import Optional
from server.app.rag.parser.models import ExtractedDocument, ExtractedSection
from server.app.rag.parser.cleaner import TextCleaner

class TxtParser:
    @staticmethod
    def parse(file_path: str, title: Optional[str] = None) -> ExtractedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="latin-1") as f:
                content = f.read()

        doc_title = title or os.path.basename(file_path)
        cleaned = TextCleaner.clean_text(content)

        # Segment by markdown headings or major double lines if possible
        sections = []
        raw_sections = cleaned.split("\n## ")
        if len(raw_sections) > 1:
            for idx, sec in enumerate(raw_sections):
                lines = sec.split("\n", 1)
                heading = lines[0].replace("#", "").strip() if idx > 0 else "Introduction"
                body = lines[1] if len(lines) > 1 else ""
                if body.strip():
                    sections.append(
                        ExtractedSection(
                            title=heading,
                            content=body.strip(),
                            page_number=1
                        )
                    )
        else:
            sections.append(
                ExtractedSection(
                    title="Content",
                    content=cleaned,
                    page_number=1
                )
            )

        return ExtractedDocument(
            title=doc_title,
            sections=sections,
            full_text=cleaned,
            metadata={"file_size": os.path.getsize(file_path)}
        )
