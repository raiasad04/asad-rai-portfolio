"""Shared abstract base models and global website settings."""
from django.core.exceptions import ValidationError
from django.db import models


class VerificationStatus(models.TextChoices):
    VERIFIED = "verified", "Verified"
    USER_CONFIRMED = "user_confirmed", "User Confirmed"
    IN_PROGRESS = "in_progress", "In Progress"
    NEEDS_VERIFICATION = "needs_verification", "Needs Verification"
    PLACEHOLDER = "placeholder", "Placeholder"


class TimeStampedModel(models.Model):
    """Abstract base model providing created and updated timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PublishableOrderedModel(TimeStampedModel):
    """Abstract base model for content managed via the admin dashboard."""

    is_published = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Only published records appear on the public portfolio.",
    )
    display_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
        help_text="Lower numbers appear first.",
    )
    verification_status = models.CharField(
        max_length=24,
        choices=VerificationStatus.choices,
        default=VerificationStatus.VERIFIED,
        db_index=True,
    )

    class Meta:
        abstract = True
        ordering = ["display_order", "-created_at"]


class WebsiteSettings(TimeStampedModel):
    """Singleton configuration model for site-wide branding, contact, and SEO."""

    site_name = models.CharField(max_length=120, default="ASAD RAI")
    brand_tagline = models.CharField(
        max_length=200,
        default="GIS & Remote Sensing Professional | Python & Digital AI Technologies",
    )
    contact_email = models.EmailField(
        blank=True,
        help_text="Public contact email shown in the Contact section.",
    )
    whatsapp_number = models.CharField(
        max_length=32,
        blank=True,
        help_text="International format digits only (e.g. 923001234567). Leave blank until confirmed.",
    )
    whatsapp_prefill_message = models.CharField(
        max_length=240,
        default="Hello Asad, I visited your portfolio website and would like to connect.",
    )
    show_whatsapp_button = models.BooleanField(default=True)
    public_location = models.CharField(
        max_length=140,
        default="Okara, Punjab, Pakistan",
        blank=True,
    )
    availability_status = models.CharField(
        max_length=80,
        default="Open to Opportunities",
        blank=True,
    )
    availability_active = models.BooleanField(default=True)

    # SEO metadata
    meta_title = models.CharField(
        max_length=160,
        default="Asad Rai | GIS, Remote Sensing & Geospatial Data Portfolio",
    )
    meta_description = models.CharField(
        max_length=320,
        default=(
            "Portfolio of Asad Rai — BS Remote Sensing & GIS graduate from University of Okara, "
            "educator, and Google AI & Python certified professional."
        ),
    )
    meta_keywords = models.CharField(
        max_length=320,
        default="Asad Rai, GIS, Remote Sensing, University of Okara, QGIS, Python, Google AI, Spatial Analysis",
    )
    canonical_url = models.URLField(blank=True)
    google_site_verification = models.CharField(max_length=120, blank=True)

    # Footer & UI
    footer_note = models.CharField(
        max_length=240,
        default="Built with precision for clarity, accuracy, and long-term growth.",
    )
    enable_animations = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Website Settings"
        verbose_name_plural = "Website Settings"

    def clean(self):
        # Clean WhatsApp number to digits and optional leading +
        if self.whatsapp_number:
            cleaned = "".join(ch for ch in self.whatsapp_number if ch.isdigit())
            if cleaned and (len(cleaned) < 8 or len(cleaned) > 15):
                raise ValidationError(
                    {"whatsapp_number": "Enter a valid international phone number (8–15 digits)."}
                )
            self.whatsapp_number = cleaned

    def save(self, *args, **kwargs):
        self.pk = 1  # Enforce singleton pattern
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def whatsapp_url(self) -> str:
        """Build the official WhatsApp click-to-chat URL if configured."""
        if not self.whatsapp_number:
            return ""
        from urllib.parse import quote

        msg = quote(self.whatsapp_prefill_message or "")
        return f"https://wa.me/{self.whatsapp_number}" + (f"?text={msg}" if msg else "")

    @classmethod
    def get_solo(cls) -> "WebsiteSettings":
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self) -> str:
        return f"Website Settings — {self.site_name}"
