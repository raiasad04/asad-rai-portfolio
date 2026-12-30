from django.contrib import admin

from apps.education.models import Education


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("degree_title", "institution", "period_display", "grade_or_cgpa", "is_published", "display_order")
    list_filter = ("is_published", "verification_status")
    search_fields = ("degree_title", "institution", "department", "subject_areas")
    list_editable = ("is_published", "display_order")
