"""XML sitemap configuration for SEO."""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class PortfolioSitemap(Sitemap):
    changefreq = "weekly"
    priority = 1.0
    protocol = "https"

    def items(self):
        return ["portfolio:index"]

    def location(self, item):
        return reverse(item)
