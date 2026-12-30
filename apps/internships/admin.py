from django.contrib import admin

from apps.internships.models import Internship


@admin.register(Internship)
class InternshipAdmin(admin.ModelAdmin):
    list_display = ("title", "organization", "category", "date_range_display", "is_published", "verification_status", "display_order")
    list_filter = ("category", "is_published", "verification_status")
    search_fields = ("organization", "title", "description", "reference_number")
    list_editable = ("is_published", "display_order")
