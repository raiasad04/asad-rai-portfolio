"""Education model for academic qualifications and transcripts."""
from django.db import models

from apps.core.models import PublishableOrderedModel


class Education(PublishableOrderedModel):
    """Represents an academic degree or qualification."""

    degree_title = models.CharField(max_length=200)
    institution = models.CharField(
        max_length=200,
        blank=True,
        help_text="Institution name (leave blank if pending confirmation).",
    )
    department = models.CharField(max_length=180, blank=True)
    location = models.CharField(max_length=140, blank=True)
    start_year = models.PositiveSmallIntegerField()
    completion_year = models.PositiveSmallIntegerField(blank=True, null=True)
    start_date_label = models.CharField(max_length=60, blank=True, help_text="Optional exact label e.g. '14 Nov 2022'.")
    completion_date_label = models.CharField(max_length=60, blank=True, help_text="Optional exact label e.g. '27 Jul 2026'.")
    grade_or_cgpa = models.CharField(max_length=60, blank=True, help_text="e.g. '3.47 / 4.00 CGPA'.")
    is_current = models.BooleanField(default=False)
    subject_areas = models.TextField(
        blank=True,
        help_text="Comma-separated relevant subject areas studied.",
    )
    academic_achievements = models.TextField(
        blank=True,
        help_text="One item per line.",
    )
    degree_document = models.ForeignKey(
        "documents.Document",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="education_degrees",
    )
    supporting_document = models.ForeignKey(
        "documents.Document",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="education_supporting",
    )

    class Meta:
        ordering = ["display_order", "-completion_year", "-start_year"]
        verbose_name = "Education Entry"
        verbose_name_plural = "Education Entries"

    @property
    def subjects_list(self) -> list[str]:
        return [s.strip() for s in self.subject_areas.split(",") if s.strip()]

    @property
    def achievements_list(self) -> list[str]:
        return [line.strip("•- ") for line in self.academic_achievements.splitlines() if line.strip()]

    @property
    def period_display(self) -> str:
        if self.start_date_label and self.completion_date_label:
            return f"{self.start_date_label} — {self.completion_date_label}"
        if self.is_current:
            return f"{self.start_year} — Present"
        if self.completion_year:
            return f"{self.start_year} — {self.completion_year}"
        return str(self.start_year)

    def __str__(self) -> str:
        return f"{self.degree_title}" + (f" — {self.institution}" if self.institution else "")
