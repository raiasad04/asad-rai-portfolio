"""Upload validation tests ensuring spoofed extensions and disallowed types are rejected."""
import io
import zipfile

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from apps.core.validators import validate_document_file, validate_image_file


class UploadSecurityTest(TestCase):
    def test_valid_pdf_accepted(self):
        pdf = SimpleUploadedFile("sample.pdf", b"%PDF-1.7\n%sample", content_type="application/pdf")
        validate_document_file(pdf)  # Should not raise

    def test_spoofed_pdf_rejected(self):
        fake = SimpleUploadedFile("evil.pdf", b"<?php echo 'hack'; ?>", content_type="application/pdf")
        with self.assertRaises(ValidationError):
            validate_document_file(fake)

    def test_disallowed_extension_rejected(self):
        exe = SimpleUploadedFile("run.exe", b"MZ\x90\x00", content_type="application/octet-stream")
        with self.assertRaises(ValidationError):
            validate_document_file(exe)

    def test_svg_image_rejected(self):
        svg = SimpleUploadedFile("xss.svg", b"<svg onload=alert(1)></svg>", content_type="image/svg+xml")
        with self.assertRaises(ValidationError):
            validate_image_file(svg)

    def test_valid_docx_accepted(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("word/document.xml", "<w:document/>")
        docx = SimpleUploadedFile("report.docx", buf.getvalue())
        validate_document_file(docx)  # Should not raise

    def test_plain_zip_renamed_docx_rejected(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("not_a_docx.txt", "hello")
        fake_docx = SimpleUploadedFile("fake.docx", buf.getvalue())
        with self.assertRaises(ValidationError):
            validate_document_file(fake_docx)
