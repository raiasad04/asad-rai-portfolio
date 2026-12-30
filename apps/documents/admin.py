from django.contrib import admin

from apps.documents.models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "visibility", "file_type_label", "file_size_display", "created_at")
    list_filter = ("category", "visibility", "file_extension")
    search_fields = ("title", "description", "original_filename")
    readonly_fields = ("slug", "original_filename", "file_extension", "file_size_bytes", "mime_type", "created_at", "updated_at")
