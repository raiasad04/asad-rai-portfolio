"""Integration tests for public single-page views, API, SEO, and contact form."""
import datetime

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.certificates.models import Certificate
from apps.contact.models import ContactMessage
from apps.portfolio.models import Profile, Skill


class PublicViewsTest(TestCase):
    def setUp(self):
        cache.clear()
        Profile.objects.create(full_name="Asad Rai", designation="GIS & RS Graduate", is_active=True)
        Skill.objects.create(name="GIS", show_in_orbit=True, orbit_ring=1)
        Certificate.objects.create(
            title="Google AI Professional Certificate",
            issuing_organization="Google",
            issue_date=datetime.date(2026, 7, 12),
            is_published=True,
        )

    def test_home_page_renders_all_seven_sections(self):
        response = self.client.get(reverse("portfolio:index"))
        self.assertEqual(response.status_code, 200)
        for section_id in ("home", "experience", "internships", "achievements", "certificates", "education", "contact"):
            self.assertContains(response, f'id="{section_id}"')
        self.assertContains(response, "Asad Rai")
        self.assertContains(response, "Google AI Professional Certificate")
        self.assertContains(response, "application/ld+json")

    def test_seo_endpoints_and_health_check(self):
        self.assertEqual(self.client.get("/robots.txt").status_code, 200)
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)
        health = self.client.get(reverse("portfolio:health"))
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["status"], "ok")

    def test_portfolio_api_overview(self):
        resp = self.client.get(reverse("portfolio:api_overview"))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["profile"]["full_name"], "Asad Rai")
        self.assertEqual(len(data["certificates"]), 1)

    def test_contact_form_valid_ajax_submission(self):
        resp = self.client.post(
            reverse("contact:submit"),
            data={
                "full_name": "Visitor One",
                "email": "visitor@example.com",
                "subject": "GIS Collaboration",
                "message": "Hello, I would love to discuss a spatial analysis project.",
                "website": "",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["ok"])
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_contact_form_honeypot_blocks_spam_silently(self):
        resp = self.client.post(
            reverse("contact:submit"),
            data={
                "full_name": "Spam Bot",
                "email": "bot@spam.example",
                "subject": "Buy links",
                "message": "Automated spam message text here.",
                "website": "http://spam.example",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_contact_form_validation_error(self):
        resp = self.client.post(
            reverse("contact:submit"),
            data={"full_name": "A", "email": "not-an-email", "subject": "Hi", "message": "Short"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertFalse(resp.json()["ok"])
