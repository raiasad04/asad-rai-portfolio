from django.contrib import admin

from apps.contact.models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "subject", "is_read", "email_notification_sent", "created_at")
    list_filter = ("is_read", "is_archived", "email_notification_sent")
    search_fields = ("full_name", "email", "subject", "message")
    readonly_fields = ("full_name", "email", "subject", "message", "ip_address", "user_agent", "created_at", "updated_at")
