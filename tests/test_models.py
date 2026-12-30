"""Model unit tests covering core singletons, portfolio models, and relationships."""
import datetime

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.core.models import WebsiteSettings
from apps.education.models import Education
from apps.experience.models import Experience
from apps.internships.models import Internship
from apps.portfolio.models import Profile, Skill


class CoreAndPortfolioModelsTest(TestCase):
    def test_website_settings_singleton(self):
        s1 = WebsiteSettings.get_solo()
        s2 = WebsiteSettings.get_solo()
        self.assertEqual(s1.pk, s2.pk)
        self.assertEqual(WebsiteSettings.objects.count(), 1)

    def test_whatsapp_url_validation_and_generation(self):
        s = WebsiteSettings.get_solo()
        s.whatsapp_number = "+92 300 1234567"
        s.save()
        self.assertEqual(s.whatsapp_number, "923001234567")
        self.assertTrue(s.whatsapp_url.startswith("https://wa.me/923001234567?text="))

        s.whatsapp_number = "123"
        with self.assertRaises(ValidationError):
            s.save()

    def test_experience_date_range_and_lists(self):
        exp = Experience.objects.create(
            organization="Test School",
            job_title="Teacher",
            start_date=datetime.date(2021, 8, 15),
            end_date=datetime.date(2026, 10, 20),
            responsibilities="• Taught GIS\n- Built labs",
        )
        self.assertEqual(exp.date_range_display, "Aug 2021 — Oct 2026")
        self.assertEqual(exp.responsibilities_list, ["Taught GIS", "Built labs"])

    def test_internship_skills_list(self):
        intern = Internship.objects.create(
            organization="ISPR",
            title="Summer Internship",
            start_date=datetime.date(2025, 7, 14),
            end_date=datetime.date(2025, 8, 22),
            skills_gained="Research, Communication, Teamwork",
        )
        self.assertEqual(intern.skills_list, ["Research", "Communication", "Teamwork"])

    def test_education_period_display(self):
        edu = Education.objects.create(
            degree_title="BS Remote Sensing and GIS",
            institution="University of Okara",
            start_year=2022,
            completion_year=2026,
            start_date_label="14 Nov 2022",
            completion_date_label="27 Jul 2026",
        )
        self.assertEqual(edu.period_display, "14 Nov 2022 — 27 Jul 2026")

    def test_profile_and_skill_creation(self):
        profile = Profile.objects.create(full_name="Asad Rai", is_active=True)
        skill = Skill.objects.create(name="QGIS", show_in_orbit=True)
        self.assertEqual(Profile.get_active(), profile)
        self.assertIn("QGIS", str(skill))
