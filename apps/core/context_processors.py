"""Global template context processors."""
from apps.core.models import WebsiteSettings


def site_context(request):
    """Provide website settings, active profile, and social links to templates."""
    from apps.contact.models import ContactMessage
    from apps.portfolio.models import Profile, SocialLink

    site_settings = WebsiteSettings.get_solo()
    profile = Profile.get_active()
    social_links = list(SocialLink.objects.filter(is_published=True).order_by("display_order", "name"))

    unread_count = 0
    if request.user.is_authenticated and request.user.is_staff:
        unread_count = ContactMessage.objects.filter(is_read=False).count()

    return {
        "site_settings": site_settings,
        "portfolio_profile": profile,
        "social_links": social_links,
        "unread_messages_count": unread_count,
    }
