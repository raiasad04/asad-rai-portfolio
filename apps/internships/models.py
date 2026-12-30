"""Internship model supporting certificates, categories, and skills gained."""
from django.db import models

from apps.core.models import PublishableOrderedModel
from apps.core.validators import randomized_upload_path, validate_image_file


class InternshipCategory(models.TextChoices):
    MEDIA_PR = "media_pr", "Communications & Public Relations"
    GIS_RS = "gis_rs", "GIS & Remote Sensing"
    IT_RESEARCH = "it_research", "IT & Research"
    DATA_AI = "data_ai", "Data & AI"
    EDUCATION = "education", "Education"
    OTHER = "other", "Other"


class Internship(PublishableOrderedModel):
    """Represents an internship or structured industrial training program."""

    organization = models.CharField(max_length=180)
    title = models.CharField(max_length=160)
    category = models.CharField(
        max_length=24,
        choices=InternshipCategory.choices,
        default=InternshipCategory.IT_RESEARCH,
        db_index=True,
    )
    location = models.CharField(max_length=160, blank=True)
    duration_label = models.CharField(
        max_length=80,
        blank=True,
        help_text="e.g. '6 Weeks' or 'Summer 2025'.",
    )
    start_date = models.DateField(db_index=True)
    end_date = models.DateField(blank=True, null=True)
    is_ongoing = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    skills_gained = models.CharField(
        max_length=320,
        blank=True,
        help_text="Comma-separated skills gained during the internship.",
    )
    reference_number = models.CharField(
        max_length=80,
        blank=True,
        help_text="Official serial or certificate reference number, if public.",
    )
    organization_logo = models.ImageField(
        upload_to=randomized_upload_path("logos/internships"),
        validators=[validate_image_file],
        blank=True,
        null=True,
    )
    certificate_document = models.ForeignKey(
        "documents.Document",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="internships",
    )

    class Meta:
        ordering = ["display_order", "-start_date"]
        verbose_name = "Internship"
        verbose_name_plural = "Internships"

    @property
    def skills_list(self) -> list[str]:
        return [s.strip() for s in self.skills_gained.split(",") if s.strip()]

    @property
    def date_range_display(self) -> str:
        start = self.start_date.strftime("%d %b %Y")
        if self.is_ongoing:
            return f"{start} — Ongoing"
        if self.end_date:
            return f"{start} — {self.end_date.strftime('%d %b %Y')}"
        return start

    def __str__(self) -> str:
        return f"{self.title} — {self.organization}"
