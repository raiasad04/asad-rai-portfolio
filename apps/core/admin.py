from django.contrib import admin

from apps.core.models import WebsiteSettings


@admin.register(WebsiteSettings)
class WebsiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Brand & Identity", {"fields": ("site_name", "brand_tagline", "public_location")}),
        (
            "Contact & Availability",
            {
                "fields": (
                    "contact_email",
                    "whatsapp_number",
                    "whatsapp_prefill_message",
                    "show_whatsapp_button",
                    "availability_active",
                    "availability_status",
                )
            },
        ),
        (
            "SEO Metadata",
            {
                "fields": (
                    "meta_title",
                    "meta_description",
                    "meta_keywords",
                    "canonical_url",
                    "google_site_verification",
                )
            },
        ),
        ("Footer & Experience", {"fields": ("footer_note", "enable_animations")}),
    )

    def has_add_permission(self, request):
        return not WebsiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
