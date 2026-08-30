import os
import hashlib
from typing import Tuple
from fastapi import UploadFile
from server.app.config import settings
from server.app.utils.exceptions import AppException

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
    "text/markdown",
    "application/octet-stream"
}

class StorageService:
    @staticmethod
    def get_upload_dir() -> str:
        upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        return upload_dir

    @classmethod
    def save_file(cls, file: UploadFile) -> Tuple[str, str, int, str]:
        """
        Validates and saves an uploaded file to disk.
        Returns: (file_path, content_hash, file_size, storage_key)
        """
        filename = file.filename or "unknown"
        ext = os.path.splitext(filename)[1].lower()

        if ext not in ALLOWED_EXTENSIONS:
            raise AppException(
                code="UNSUPPORTED_FILE_TYPE",
                message=f"File extension '{ext}' is not supported. Allowed formats: PDF, DOCX, TXT, MD.",
                status_code=400
            )

        content = file.file.read()
        file_size = len(content)

        max_size_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if file_size > max_size_bytes:
            raise AppException(
                code="FILE_TOO_LARGE",
                message=f"File size ({round(file_size / (1024*1024), 2)}MB) exceeds maximum limit of {settings.MAX_UPLOAD_SIZE_MB}MB.",
                status_code=400
            )

        content_hash = hashlib.sha256(content).hexdigest()
        storage_key = f"{content_hash}_{filename}"
        file_path = os.path.join(cls.get_upload_dir(), storage_key)

        with open(file_path, "wb") as f:
            f.write(content)

        return file_path, content_hash, file_size, storage_key

    @classmethod
    def get_file_path(cls, storage_key: str) -> str:
        return os.path.join(cls.get_upload_dir(), storage_key)
