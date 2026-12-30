"""Experience model for work and teaching history."""
from django.db import models

from apps.core.models import PublishableOrderedModel
from apps.core.validators import randomized_upload_path, validate_image_file


class EmploymentType(models.TextChoices):
    FULL_TIME = "full_time", "Full-time"
    PART_TIME = "part_time", "Part-time"
    CONTRACT = "contract", "Contract"
    TEACHING = "teaching", "Teaching / Academic"
    FREELANCE = "freelance", "Freelance"
    VOLUNTEER = "volunteer", "Volunteer"


class Experience(PublishableOrderedModel):
    """Represents a professional role or teaching position."""

    organization = models.CharField(max_length=180)
    job_title = models.CharField(max_length=160)
    role_progression = models.CharField(
        max_length=180,
        blank=True,
        help_text="Optional progression note (e.g. Teacher → Computer Head Teacher).",
    )
    employment_type = models.CharField(
        max_length=24,
        choices=EmploymentType.choices,
        default=EmploymentType.FULL_TIME,
    )
    location = models.CharField(max_length=140, blank=True)
    start_date = models.DateField(db_index=True)
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False, db_index=True)
    summary = models.TextField(blank=True)
    responsibilities = models.TextField(
        blank=True,
        help_text="Enter one responsibility per line.",
    )
    key_achievements = models.TextField(
        blank=True,
        help_text="Enter one key achievement per line.",
    )
    organization_logo = models.ImageField(
        upload_to=randomized_upload_path("logos/experience"),
        validators=[validate_image_file],
        blank=True,
        null=True,
    )
    supporting_document = models.ForeignKey(
        "documents.Document",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="experiences",
    )

    class Meta:
        ordering = ["display_order", "-is_current", "-start_date"]
        verbose_name = "Experience"
        verbose_name_plural = "Experience Entries"

    @property
    def responsibilities_list(self) -> list[str]:
        return [line.strip("•- ") for line in self.responsibilities.splitlines() if line.strip()]

    @property
    def achievements_list(self) -> list[str]:
        return [line.strip("•- ") for line in self.key_achievements.splitlines() if line.strip()]

    @property
    def date_range_display(self) -> str:
        start = self.start_date.strftime("%b %Y")
        if self.is_current:
            return f"{start} — Present"
        if self.end_date:
            return f"{start} — {self.end_date.strftime('%b %Y')}"
        return start

    def __str__(self) -> str:
        return f"{self.job_title} at {self.organization}"
