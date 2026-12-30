"""Security tests covering auth permissions, private document protection, and headers."""
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.test import TestCase
from django.urls import reverse

from apps.documents.models import Document, DocumentVisibility

User = get_user_model()


class SecurityTest(TestCase):
    def setUp(self):
        self.regular_user = User.objects.create_user(username="regular", password="StrongPassword!123")
        self.staff_user = User.objects.create_superuser(
            username="admin_tester", email="admin@example.com", password="StrongPassword!123"
        )
        self.private_doc = Document(
            title="Private Transcript",
            visibility=DocumentVisibility.PRIVATE,
        )
        self.private_doc.file.save("transcript.pdf", ContentFile(b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n"), save=True)

        self.public_doc = Document(
            title="Public Certificate",
            visibility=DocumentVisibility.PUBLIC,
        )
        self.public_doc.file.save("cert.pdf", ContentFile(b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n"), save=True)

    def test_dashboard_requires_login(self):
        resp = self.client.get(reverse("dashboard:home"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/dashboard/login/", resp.headers["Location"])

    def test_non_staff_user_forbidden_from_dashboard(self):
        self.client.force_login(self.regular_user)
        resp = self.client.get(reverse("dashboard:home"))
        self.assertEqual(resp.status_code, 403)

    def test_staff_user_can_access_dashboard_and_crud(self):
        self.client.force_login(self.staff_user)
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:module_list", args=["certificates"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:profile")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:settings")).status_code, 200)

    def test_private_document_blocked_for_anonymous_and_regular_users(self):
        self.assertEqual(self.client.get(reverse("documents:view", args=[self.private_doc.slug])).status_code, 403)
        self.assertEqual(self.client.get(reverse("documents:download", args=[self.private_doc.slug])).status_code, 403)

        self.client.force_login(self.regular_user)
        self.assertEqual(self.client.get(reverse("documents:download", args=[self.private_doc.slug])).status_code, 403)

    def test_private_document_allowed_for_staff(self):
        self.client.force_login(self.staff_user)
        resp = self.client.get(reverse("documents:download", args=[self.private_doc.slug]))
        self.assertEqual(resp.status_code, 200)
        self.assertIn("no-store", resp.headers.get("Cache-Control", ""))

    def test_public_document_download_headers(self):
        resp = self.client.get(reverse("documents:download", args=[self.public_doc.slug]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertIn("attachment", resp.headers.get("Content-Disposition", ""))

    def test_security_headers_present_on_home(self):
        resp = self.client.get(reverse("portfolio:index"))
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertIn("Permissions-Policy", resp.headers)
        self.assertIn("Content-Security-Policy", resp.headers)
