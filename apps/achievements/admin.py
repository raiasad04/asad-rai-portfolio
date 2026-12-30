from django.contrib import admin

from apps.achievements.models import Achievement


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "organization", "date_awarded", "is_published", "display_order")
    list_filter = ("category", "is_published", "verification_status")
    search_fields = ("title", "organization", "description")
    list_editable = ("is_published", "display_order")
