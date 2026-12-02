from pathlib import Path
from app.core.config import get_settings
from app.utils.validators import sanitize_filename, validate_file_extension


class StorageService:
    """Local/Supabase-ready storage abstraction with file validation."""

    def validate_upload(self, filename: str, size_bytes: int) -> str:
        settings = get_settings()
        if not validate_file_extension(filename):
            raise ValueError("Unsupported file type. Allowed: .pdf, .txt, .docx")
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if size_bytes > max_bytes:
            raise ValueError(f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.")
        return sanitize_filename(filename)

    def ensure_local_dir(self, base: str = "generated_docs") -> Path:
        path = Path(base)
        path.mkdir(parents=True, exist_ok=True)
        return path


storage_service = StorageService()
