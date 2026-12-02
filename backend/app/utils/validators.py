from typing import Iterable


ALLOWED_UPLOAD_EXTENSIONS = {".pdf", ".txt", ".docx"}


def validate_file_extension(filename: str, allowed: Iterable[str] = ALLOWED_UPLOAD_EXTENSIONS) -> bool:
    lower = filename.lower().strip()
    return any(lower.endswith(ext) for ext in allowed)


def sanitize_filename(filename: str) -> str:
    keep = [ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in filename.strip()]
    return "".join(keep)[:120] or "document"
