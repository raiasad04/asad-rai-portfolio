"""Certificate model linked to centralized Document storage."""
from django.db import models

from apps.core.models import PublishableOrderedModel


class CertificateCategory(models.TextChoices):
    AI_DATA = "ai_data", "AI & Data Science"
    PROGRAMMING = "programming", "Programming & Web"
    GIS_RS = "gis_rs", "GIS & Remote Sensing"
    INTERNSHIP = "internship", "Internship"
    PRODUCTIVITY = "productivity", "Productivity & Tools"
    MARKETING = "marketing", "Digital Marketing"
    ACADEMIC = "academic", "Academic"
    TRAINING = "training", "Professional Training"


class Certificate(PublishableOrderedModel):
    """Represents a verified certificate or professional credential."""

    title = models.CharField(max_length=220)
    issuing_organization = models.CharField(max_length=180)
    platform = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional platform or program (e.g. Coursera, Udemy, ISPR).",
    )
    category = models.CharField(
        max_length=24,
        choices=CertificateCategory.choices,
        default=CertificateCategory.TRAINING,
        db_index=True,
    )
    credential_type = models.CharField(
        max_length=80,
        default="Course Certificate",
        help_text="e.g. Professional Certificate, Course Certificate, Certificate of Completion, Participation.",
    )
    issue_date = models.DateField(blank=True, null=True, db_index=True)
    expiry_date = models.DateField(blank=True, null=True)
    credential_id = models.CharField(max_length=140, blank=True)
    verification_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    document = models.ForeignKey(
        "documents.Document",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="certificates",
    )
    is_featured = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["display_order", "-is_featured", "-issue_date", "title"]
        indexes = [
            models.Index(fields=["category", "is_published"]),
            models.Index(fields=["-issue_date"]),
        ]
        verbose_name = "Certificate"
        verbose_name_plural = "Certificates"

    def __str__(self) -> str:
        return f"{self.title} — {self.issuing_organization}"
