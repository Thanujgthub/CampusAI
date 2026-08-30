import re
from typing import List, Dict, Any
from server.app.rag.parser.models import ExtractedDocument

class TextChunker:
    def __init__(self, target_chunk_size: int = 750, chunk_overlap: int = 100):
        # 1 token ≈ 4 characters
        self.target_chars = target_chunk_size * 4
        self.overlap_chars = chunk_overlap * 4

    def chunk_document(self, doc: ExtractedDocument, document_id: str, document_version_id: str = None) -> List[Dict[str, Any]]:
        chunks_data = []
        chunk_index = 0

        for section in doc.sections:
            section_title = section.title
            page_number = section.page_number
            content = section.content.strip()

            if not content:
                continue

            # If section content fits in one chunk
            if len(content) <= self.target_chars:
                token_count = max(1, len(content) // 4)
                chunks_data.append({
                    "document_id": document_id,
                    "document_version_id": document_version_id,
                    "chunk_index": chunk_index,
                    "text": content,
                    "page_number": page_number,
                    "section_title": section_title,
                    "token_count": token_count,
                    "metadata": {
                        "document_title": doc.title,
                        "page": page_number,
                        "section": section_title
                    }
                })
                chunk_index += 1
                continue

            # Split larger sections on paragraph or sentence boundaries
            paragraphs = re.split(r"\n\n+", content)
            current_buffer = []
            current_len = 0

            for p in paragraphs:
                p = p.strip()
                if not p:
                    continue

                if current_len + len(p) + 2 > self.target_chars and current_buffer:
                    chunk_text = "\n\n".join(current_buffer)
                    chunks_data.append({
                        "document_id": document_id,
                        "document_version_id": document_version_id,
                        "chunk_index": chunk_index,
                        "text": chunk_text,
                        "page_number": page_number,
                        "section_title": section_title,
                        "token_count": max(1, len(chunk_text) // 4),
                        "metadata": {
                            "document_title": doc.title,
                            "page": page_number,
                            "section": section_title
                        }
                    })
                    chunk_index += 1

                    # Retain overlap from end of buffer
                    overlap_buffer = []
                    overlap_len = 0
                    for prev_p in reversed(current_buffer):
                        if overlap_len + len(prev_p) < self.overlap_chars:
                            overlap_buffer.insert(0, prev_p)
                            overlap_len += len(prev_p)
                        else:
                            break
                    current_buffer = overlap_buffer
                    current_len = overlap_len

                current_buffer.append(p)
                current_len += len(p) + 2

            if current_buffer:
                chunk_text = "\n\n".join(current_buffer)
                chunks_data.append({
                    "document_id": document_id,
                    "document_version_id": document_version_id,
                    "chunk_index": chunk_index,
                    "text": chunk_text,
                    "page_number": page_number,
                    "section_title": section_title,
                    "token_count": max(1, len(chunk_text) // 4),
                    "metadata": {
                        "document_title": doc.title,
                        "page": page_number,
                        "section": section_title
                    }
                })
                chunk_index += 1

        return chunks_data
