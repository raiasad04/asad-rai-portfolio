"""Security validators for uploaded files and randomized filename generation."""
import os
import uuid
import zipfile
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible


@deconstructible
class randomized_upload_path:
    """Deconstructible upload_to callable that stores files under UUID names.

    Prevents path traversal, filename collisions, and information leakage from
    original filenames, while serializing cleanly into Django migrations.
    """

    def __init__(self, subfolder: str):
        self.subfolder = subfolder.strip("/")

    def __call__(self, instance, filename: str) -> str:
        ext = Path(filename).suffix.lower()
        return f"{self.subfolder}/{uuid.uuid4().hex}{ext}"

    def __eq__(self, other):
        return isinstance(other, randomized_upload_path) and self.subfolder == other.subfolder


def _check_magic_bytes(uploaded_file, ext: str) -> None:
    """Validate file signature (magic bytes) against the declared extension."""
    pos = uploaded_file.tell() if hasattr(uploaded_file, "tell") else 0
    try:
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        header = uploaded_file.read(16)
    finally:
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(pos)

    if not header:
        raise ValidationError("Uploaded file appears to be empty.")

    if ext == ".pdf":
        if not header.startswith(b"%PDF-"):
            raise ValidationError("Invalid PDF file signature.")
    elif ext == ".png":
        if not header.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValidationError("Invalid PNG image signature.")
    elif ext in {".jpg", ".jpeg"}:
        if not header.startswith(b"\xff\xd8\xff"):
            raise ValidationError("Invalid JPEG image signature.")
    elif ext == ".webp":
        if not (len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP"):
            raise ValidationError("Invalid WebP image signature.")
    elif ext == ".docx":
        if not header.startswith(b"PK\x03\x04"):
            raise ValidationError("Invalid DOCX archive signature.")
        # Verify DOCX structure contains word/document.xml
        try:
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(0)
            with zipfile.ZipFile(uploaded_file) as zf:
                names = zf.namelist()
                if "word/document.xml" not in names:
                    raise ValidationError("File is a ZIP archive but not a valid DOCX document.")
                # Guard against zip bombs (check uncompressed total size <= 80 MB)
                total_uncompressed = sum(info.file_size for info in zf.infolist())
                if total_uncompressed > 80 * 1024 * 1024:
                    raise ValidationError("DOCX archive expands beyond the permitted safety limit.")
        except zipfile.BadZipFile as exc:
            raise ValidationError("Corrupted DOCX archive.") from exc
        finally:
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(pos)


def validate_document_file(uploaded_file) -> None:
    """Validate document extension, size limit, and magic bytes."""
    max_size = getattr(settings, "MAX_UPLOAD_SIZE_BYTES", 15 * 1024 * 1024)
    allowed_exts = getattr(
        settings,
        "ALLOWED_DOCUMENT_EXTENSIONS",
        {".pdf", ".docx", ".jpg", ".jpeg", ".png", ".webp"},
    )

    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in allowed_exts:
        allowed_list = ", ".join(sorted(allowed_exts))
        raise ValidationError(f"Unsupported file type '{ext}'. Allowed types: {allowed_list}.")

    if uploaded_file.size > max_size:
        max_mb = round(max_size / (1024 * 1024), 1)
        raise ValidationError(f"File exceeds the maximum allowed size of {max_mb} MB.")

    if uploaded_file.size == 0:
        raise ValidationError("Uploaded file is empty.")

    _check_magic_bytes(uploaded_file, ext)


def validate_image_file(uploaded_file) -> None:
    """Validate image extension, size limit, and magic bytes (strictly no SVG)."""
    max_size = getattr(settings, "MAX_UPLOAD_SIZE_BYTES", 15 * 1024 * 1024)
    allowed_exts = getattr(
        settings,
        "ALLOWED_IMAGE_EXTENSIONS",
        {".jpg", ".jpeg", ".png", ".webp"},
    )

    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in allowed_exts:
        allowed_list = ", ".join(sorted(allowed_exts))
        raise ValidationError(f"Unsupported image type '{ext}'. Allowed types: {allowed_list}.")

    if uploaded_file.size > max_size:
        max_mb = round(max_size / (1024 * 1024), 1)
        raise ValidationError(f"Image exceeds the maximum allowed size of {max_mb} MB.")

    _check_magic_bytes(uploaded_file, ext)


def safe_download_filename(title: str, ext: str) -> str:
    """Sanitize a document title for safe Content-Disposition download headers."""
    cleaned = "".join(ch if ch.isalnum() or ch in (" ", "-", "_") else "" for ch in title).strip()
    cleaned = "_".join(cleaned.split())[:80] or "document"
    ext = ext.lower() if ext.startswith(".") else f".{ext.lower()}"
    return f"{cleaned}{ext}"
