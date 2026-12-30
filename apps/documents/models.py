"""Centralized Document model with separated public/private storage."""
import os
from pathlib import Path

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils.text import slugify

from apps.core.models import TimeStampedModel
from apps.core.validators import (
    randomized_upload_path,
    validate_document_file,
    validate_image_file,
)


def get_private_storage():
    """Storage backend pointing outside public MEDIA_ROOT so files are never exposed directly."""
    return FileSystemStorage(
        location=str(settings.PRIVATE_MEDIA_ROOT),
        base_url=None,
    )


class DocumentCategory(models.TextChoices):
    CERTIFICATE = "certificate", "Certificate"
    CV = "cv", "Curriculum Vitae (CV)"
    EDUCATION = "education", "Education Record"
    INTERNSHIP = "internship", "Internship Document"
    EXPERIENCE = "experience", "Experience Document"
    ACHIEVEMENT = "achievement", "Achievement Document"
    REPORT = "report", "Report / Research"
    OTHER = "other", "Other"


class DocumentVisibility(models.TextChoices):
    PUBLIC = "public", "Public (View & Download)"
    PRIVATE = "private", "Private (Admin Only)"


class Document(TimeStampedModel):
    """Centralized, security-validated document record.

    Files are ALWAYS stored under PRIVATE_MEDIA_ROOT with randomized UUID names
    and served strictly through authenticated/permission-checked Django views.
    That guarantees private documents can never leak via static/media URLs.
    """

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    category = models.CharField(
        max_length=24,
        choices=DocumentCategory.choices,
        default=DocumentCategory.CERTIFICATE,
        db_index=True,
    )
    visibility = models.CharField(
        max_length=16,
        choices=DocumentVisibility.choices,
        default=DocumentVisibility.PUBLIC,
        db_index=True,
    )
    file = models.FileField(
        upload_to=randomized_upload_path("docs"),
        storage=get_private_storage,
        validators=[validate_document_file],
        help_text="Allowed: PDF, DOCX, JPG, JPEG, PNG, WEBP (max 15 MB).",
    )
    preview_image = models.ImageField(
        upload_to=randomized_upload_path("doc_previews"),
        storage=get_private_storage,
        validators=[validate_image_file],
        blank=True,
        null=True,
        help_text="Optional preview thumbnail (generated automatically for PDFs/images on import).",
    )
    original_filename = models.CharField(max_length=255, blank=True, editable=False)
    file_extension = models.CharField(max_length=16, blank=True, editable=False, db_index=True)
    file_size_bytes = models.PositiveBigIntegerField(default=0, editable=False)
    mime_type = models.CharField(max_length=120, blank=True, editable=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "visibility"]),
            models.Index(fields=["file_extension"]),
        ]
        verbose_name = "Document"
        verbose_name_plural = "Documents"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:200] or "document"
            slug = base_slug
            counter = 1
            while Document.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        if self.file and hasattr(self.file, "name"):
            if not self.original_filename:
                self.original_filename = os.path.basename(self.file.name)
            ext = Path(self.file.name).suffix.lower()
            self.file_extension = ext
            try:
                self.file_size_bytes = self.file.size
            except (OSError, ValueError):
                pass
            mime_map = {
                ".pdf": "application/pdf",
                ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".png": "image/png",
                ".webp": "image/webp",
            }
            self.mime_type = mime_map.get(ext, "application/octet-stream")

        super().save(*args, **kwargs)

    @property
    def is_public(self) -> bool:
        return self.visibility == DocumentVisibility.PUBLIC

    @property
    def file_type_label(self) -> str:
        return self.file_extension.lstrip(".").upper() or "FILE"

    @property
    def file_size_display(self) -> str:
        size = float(self.file_size_bytes or 0)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024.0:
                return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    @property
    def is_pdf(self) -> bool:
        return self.file_extension == ".pdf"

    @property
    def is_docx(self) -> bool:
        return self.file_extension == ".docx"

    @property
    def is_image(self) -> bool:
        return self.file_extension in {".jpg", ".jpeg", ".png", ".webp"}

    def __str__(self) -> str:
        return f"{self.title} ({self.file_type_label})"
