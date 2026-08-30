import os
from typing import Optional
from server.app.rag.parser.models import ExtractedDocument
from server.app.rag.parser.pdf_parser import PDFParser
from server.app.rag.parser.docx_parser import DocxParser
from server.app.rag.parser.txt_parser import TxtParser
from server.app.utils.exceptions import AppException

class ParserFactory:
    @staticmethod
    def parse_file(file_path: str, title: Optional[str] = None) -> ExtractedDocument:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return PDFParser.parse(file_path, title=title)
        elif ext in (".docx", ".doc"):
            return DocxParser.parse(file_path, title=title)
        elif ext in (".txt", ".md", ".markdown"):
            return TxtParser.parse(file_path, title=title)
        else:
            raise AppException(
                code="UNSUPPORTED_FILE_TYPE",
                message=f"Unsupported document format '{ext}'",
                status_code=400
            )
