"""Secure document viewing, previewing, and download endpoints."""
import os
from pathlib import Path

from django.contrib import admin
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from apps.core.validators import safe_download_filename
from apps.documents.models import Document, DocumentVisibility


def _authorize_document_access(request, doc: Document) -> bool:
    """Only allow public documents for visitors; private ones require staff auth."""
    if doc.visibility == DocumentVisibility.PUBLIC:
        return True
    return bool(request.user.is_authenticated and request.user.is_staff)


def _open_file_or_404(field_file):
    if not field_file or not field_file.name:
        raise Http404("File not found.")
    try:
        return field_file.open("rb")
    except (FileNotFoundError, OSError, ValueError) as exc:
        raise Http404("File is missing on storage.") from exc


@require_GET
def view_document(request, slug: str):
    """Serve a document inline for authorized browser/PDF.js/Mammoth.js previews."""
    doc = get_object_or_404(Document, slug=slug)
    if not _authorize_document_access(request, doc):
        return HttpResponseForbidden("You do not have permission to view this document.")

    file_handle = _open_file_or_404(doc.file)
    safe_name = safe_download_filename(doc.title, doc.file_extension or Path(doc.file.name).suffix)
    response = FileResponse(file_handle, content_type=doc.mime_type or "application/octet-stream")
    response["Content-Disposition"] = f'inline; filename="{safe_name}"'
    response["X-Content-Type-Options"] = "nosniff"
    if doc.visibility == DocumentVisibility.PRIVATE:
        response["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    else:
        response["Cache-Control"] = "public, max-age=3600"
    return response


@require_GET
def download_document(request, slug: str):
    """Serve a document as a safe attachment download."""
    doc = get_object_or_404(Document, slug=slug)
    if not _authorize_document_access(request, doc):
        return HttpResponseForbidden("You do not have permission to download this document.")

    file_handle = _open_file_or_404(doc.file)
    safe_name = safe_download_filename(doc.title, doc.file_extension or Path(doc.file.name).suffix)
    response = FileResponse(
        file_handle,
        as_attachment=True,
        filename=safe_name,
        content_type=doc.mime_type or "application/octet-stream",
    )
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


@require_GET
def document_preview_image(request, slug: str):
    """Serve the generated thumbnail preview image for a certificate/document card."""
    doc = get_object_or_404(Document, slug=slug)
    if not _authorize_document_access(request, doc):
        return HttpResponseForbidden("You do not have permission to view this preview.")

    target = doc.preview_image if (doc.preview_image and doc.preview_image.name) else (
        doc.file if doc.is_image else None
    )
    if not target:
        raise Http404("Preview image not available.")

    file_handle = _open_file_or_404(target)
    ext = os.path.splitext(target.name)[1].lower()
    mime = {
        ".webp": "image/webp",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
    }.get(ext, "image/webp")
    response = FileResponse(file_handle, content_type=mime)
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = (
        "no-store" if doc.visibility == DocumentVisibility.PRIVATE else "public, max-age=86400"
    )
    return response
