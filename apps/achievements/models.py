"""Achievement model for awards, medals, distinctions, and milestones."""
from django.db import models

from apps.core.models import PublishableOrderedModel
from apps.core.validators import randomized_upload_path, validate_image_file


class AchievementCategory(models.TextChoices):
    ACADEMIC = "academic", "Academic Award"
    GOLD_MEDAL = "gold_medal", "Gold Medal / Distinction"
    PROFESSIONAL = "professional", "Professional Recognition"
    COMPETITION = "competition", "Competition"
    RESEARCH = "research", "Research Achievement"
    TEACHING = "teaching", "Teaching Achievement"
    INSTITUTIONAL = "institutional", "Institutional Award"
    MILESTONE = "milestone", "Special Milestone"


class Achievement(PublishableOrderedModel):
    """Represents a verified award, distinction, recognition, or milestone."""

    title = models.CharField(max_length=200)
    category = models.CharField(
        max_length=24,
        choices=AchievementCategory.choices,
        default=AchievementCategory.ACADEMIC,
        db_index=True,
    )
    organization = models.CharField(max_length=180, blank=True)
    date_awarded = models.DateField(blank=True, null=True, db_index=True)
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to=randomized_upload_path("achievements"),
        validators=[validate_image_file],
        blank=True,
        null=True,
    )
    related_document = models.ForeignKey(
        "documents.Document",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="achievements",
    )

    class Meta:
        ordering = ["display_order", "-date_awarded", "-created_at"]
        verbose_name = "Achievement"
        verbose_name_plural = "Achievements"

    def __str__(self) -> str:
        return self.title
