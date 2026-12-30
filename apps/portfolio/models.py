"""Profile, Skill, and SocialLink models powering the hero section and navbar."""
from django.db import models

from apps.core.models import PublishableOrderedModel, TimeStampedModel
from apps.core.validators import randomized_upload_path, validate_image_file


class Profile(TimeStampedModel):
    """Primary portfolio identity displayed in the navbar and central hero."""

    full_name = models.CharField(max_length=120, default="Asad Rai")
    legal_name_note = models.CharField(
        max_length=120,
        blank=True,
        help_text="Internal reference only (e.g. name appearing on official certificates). Not displayed publicly.",
    )
    brand_display = models.CharField(max_length=80, default="ASAD RAI")
    designation = models.CharField(
        max_length=200,
        default="GIS & Remote Sensing Professional | Python & Digital AI Technologies",
    )
    specialization = models.CharField(
        max_length=200,
        default="Geospatial Analysis • Satellite Imagery • Python & AI Workflows",
    )
    hero_introduction = models.TextField(
        default=(
            "BS Remote Sensing and GIS graduate from University of Okara with practical "
            "experience in teaching, technology leadership, and research — connecting "
            "spatial data with Python and modern AI workflows."
        ),
    )
    short_biography = models.TextField(blank=True)
    profile_image = models.ImageField(
        upload_to=randomized_upload_path("profile"),
        validators=[validate_image_file],
        blank=True,
        null=True,
        help_text="Portrait image used in BOTH the navbar logo and central hero section.",
    )
    avatar_image = models.ImageField(
        upload_to=randomized_upload_path("profile"),
        validators=[validate_image_file],
        blank=True,
        null=True,
        help_text="Optional tightly cropped version for the navbar circular logo (falls back to profile image).",
    )
    cv_document = models.ForeignKey(
        "documents.Document",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="profile_cvs",
        help_text="Upload your approved public CV in Document Management and link it here.",
    )
    primary_cta_label = models.CharField(max_length=60, default="View My Experience")
    secondary_cta_label = models.CharField(max_length=60, default="Contact Me")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

    @classmethod
    def get_active(cls):
        return cls.objects.filter(is_active=True).select_related("cv_document").first()

    def __str__(self) -> str:
        return f"{self.full_name} — {self.designation}"


class SkillCategory(models.TextChoices):
    GIS_RS = "gis_rs", "GIS & Remote Sensing"
    PYTHON_DATA = "python_data", "Python & Geospatial Data"
    WEB_DIGITAL = "web_digital", "Web & Digital Technologies"
    AI_TOOLS = "ai_tools", "AI & Research Tools"
    PROFESSIONAL = "professional", "Teaching & Professional"


class SkillProficiencyStage(models.TextChoices):
    PRACTICAL = "practical", "Practical Experience"
    WORKING = "working", "Working Knowledge"
    LEARNING = "learning", "Currently Learning"


class Skill(PublishableOrderedModel):
    """Represents a skill shown in the hero circular orbit and/or skills summary."""

    name = models.CharField(max_length=80, unique=True)
    category = models.CharField(
        max_length=24,
        choices=SkillCategory.choices,
        default=SkillCategory.GIS_RS,
        db_index=True,
    )
    stage = models.CharField(
        max_length=24,
        choices=SkillProficiencyStage.choices,
        default=SkillProficiencyStage.WORKING,
        db_index=True,
    )
    icon_name = models.CharField(
        max_length=48,
        default="sparkles",
        help_text="Lucide icon name (e.g. map, globe, layers, code-2, cpu, database).",
    )
    show_in_orbit = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Display this skill floating in the circular orbit around the hero portrait.",
    )
    orbit_ring = models.PositiveSmallIntegerField(
        default=1,
        choices=[(1, "Inner Orbit"), (2, "Outer Orbit")],
        help_text="Orbit ring placement for visual balance.",
    )
    accent_color = models.CharField(
        max_length=16,
        default="purple",
        choices=[("purple", "Electric Purple"), ("green", "Laser Neon Green")],
    )

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Skill"
        verbose_name_plural = "Skills"

    def __str__(self) -> str:
        return f"{self.name} ({self.get_stage_display()})"


class SocialLink(PublishableOrderedModel):
    """Configurable social and professional profile links."""

    name = models.CharField(max_length=60)
    platform = models.CharField(
        max_length=40,
        choices=[
            ("linkedin", "LinkedIn"),
            ("github", "GitHub"),
            ("email", "Email"),
            ("whatsapp", "WhatsApp"),
            ("orcid", "ORCID / Scholar"),
            ("twitter", "X / Twitter"),
            ("facebook", "Facebook"),
            ("instagram", "Instagram"),
            ("youtube", "YouTube"),
            ("website", "Website"),
        ],
        default="linkedin",
    )
    url = models.URLField(max_length=320)
    icon_name = models.CharField(max_length=40, default="link")

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Social Link"
        verbose_name_plural = "Social Links"

    def __str__(self) -> str:
        return self.name
