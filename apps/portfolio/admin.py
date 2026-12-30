from django.contrib import admin

from apps.portfolio.models import Profile, Skill, SocialLink


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "designation", "is_active", "updated_at")
    list_filter = ("is_active",)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "stage", "show_in_orbit", "orbit_ring", "accent_color", "is_published", "display_order")
    list_filter = ("category", "stage", "show_in_orbit", "orbit_ring", "is_published")
    search_fields = ("name",)
    list_editable = ("show_in_orbit", "orbit_ring", "is_published", "display_order")


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ("name", "platform", "url", "is_published", "display_order")
    list_filter = ("platform", "is_published")
    list_editable = ("is_published", "display_order")
