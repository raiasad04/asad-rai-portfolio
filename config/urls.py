"""Root URL configuration for the professional portfolio project."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.core.sitemaps import PortfolioSitemap
from apps.portfolio import views as portfolio_views

sitemaps = {
    "portfolio": PortfolioSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("dashboard/", include("apps.dashboard.urls")),
    path("documents/", include("apps.documents.urls")),
    path("contact/", include("apps.contact.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", portfolio_views.robots_txt, name="robots_txt"),
    path("", include("apps.portfolio.urls")),
]

# Custom error handlers
handler403 = "apps.portfolio.views.custom_403"
handler404 = "apps.portfolio.views.custom_404"
handler500 = "apps.portfolio.views.custom_500"

# Serve ONLY public MEDIA_ROOT in local development (never PRIVATE_MEDIA_ROOT!)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "ASAD RAI — Portfolio Admin"
admin.site.site_title = "Portfolio Admin"
admin.site.index_title = "Content Management System"
