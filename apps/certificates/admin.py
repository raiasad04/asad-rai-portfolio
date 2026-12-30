from django.contrib import admin

from apps.certificates.models import Certificate


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("title", "issuing_organization", "category", "issue_date", "credential_id", "is_featured", "is_published", "display_order")
    list_filter = ("category", "is_featured", "is_published", "verification_status")
    search_fields = ("title", "issuing_organization", "credential_id", "platform")
    list_editable = ("is_featured", "is_published", "display_order")
