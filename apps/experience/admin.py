from django.contrib import admin

from apps.experience.models import Experience


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("job_title", "organization", "employment_type", "date_range_display", "is_current", "is_published", "display_order")
    list_filter = ("employment_type", "is_current", "is_published", "verification_status")
    search_fields = ("organization", "job_title", "summary")
    list_editable = ("is_published", "display_order")
