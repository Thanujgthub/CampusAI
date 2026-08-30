import os
from typing import Optional
import docx
from server.app.rag.parser.models import ExtractedDocument, ExtractedSection
from server.app.rag.parser.cleaner import TextCleaner

class DocxParser:
    @staticmethod
    def parse(file_path: str, title: Optional[str] = None) -> ExtractedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        doc = docx.Document(file_path)
        doc_title = title or os.path.basename(file_path)
        sections = []
        full_text_parts = []

        current_heading = "General"
        current_paragraphs = []

        for p in doc.paragraphs:
            text = p.text.strip()
            if not text:
                continue

            if p.style.name.startswith("Heading"):
                if current_paragraphs:
                    cleaned_body = TextCleaner.clean_text("\n".join(current_paragraphs))
                    if cleaned_body:
                        sections.append(
                            ExtractedSection(
                                title=current_heading,
                                content=cleaned_body,
                                page_number=1
                            )
                        )
                        full_text_parts.append(cleaned_body)
                    current_paragraphs = []
                current_heading = text
            else:
                current_paragraphs.append(text)

        if current_paragraphs:
            cleaned_body = TextCleaner.clean_text("\n".join(current_paragraphs))
            if cleaned_body:
                sections.append(
                    ExtractedSection(
                        title=current_heading,
                        content=cleaned_body,
                        page_number=1
                    )
                )
                full_text_parts.append(cleaned_body)

        # Also extract table text
        table_texts = []
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    table_texts.append(row_text)

        if table_texts:
            table_content = "\n".join(table_texts)
            sections.append(
                ExtractedSection(
                    title="Tables",
                    content=table_content,
                    page_number=1
                )
            )
            full_text_parts.append(table_content)

        return ExtractedDocument(
            title=doc_title,
            sections=sections,
            full_text="\n\n".join(full_text_parts),
            metadata={"paragraphs": len(doc.paragraphs), "tables": len(doc.tables)}
        )
