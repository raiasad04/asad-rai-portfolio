"""Idempotent importer for verified profile content and original certificates.

Reads original files from SOURCE_CONTENT_DIR strictly in read-only mode.
NEVER renames, moves, modifies, or deletes any original user file.
Generates optimized WebP preview thumbnails for PDF and image certificates.
"""
import datetime
import io
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image

from apps.certificates.models import Certificate, CertificateCategory
from apps.core.models import VerificationStatus, WebsiteSettings
from apps.documents.models import Document, DocumentCategory, DocumentVisibility
from apps.education.models import Education
from apps.experience.models import EmploymentType, Experience
from apps.internships.models import Internship, InternshipCategory
from apps.portfolio.models import (
    Profile,
    Skill,
    SkillCategory,
    SkillProficiencyStage,
)

# Exact verified metadata extracted from original certificate PDFs/images
VERIFIED_CERTIFICATES = [
    {
        "filename": "Google AI Specialization.pdf",
        "title": "Google AI Professional Certificate",
        "issuer": "Google",
        "platform": "Coursera",
        "category": CertificateCategory.AI_DATA,
        "credential_type": "Professional Certificate (7 Courses)",
        "issue_date": datetime.date(2026, 7, 12),
        "credential_id": "54VTMNYB6M42",
        "verification_url": "https://coursera.org/verify/professional-cert/54VTMNYB6M42",
        "is_featured": True,
        "display_order": 1,
        "description": (
            "Completed 7 Google AI courses covering AI Fundamentals, Brainstorming & Planning, "
            "Research & Insights, Writing & Communicating, Content Creation, Data Analysis, "
            "and App Building."
        ),
    },
    {
        "filename": "Python Crash Course By Google.pdf",
        "title": "Crash Course on Python",
        "issuer": "Google",
        "platform": "Coursera",
        "category": CertificateCategory.PROGRAMMING,
        "credential_type": "Course Certificate",
        "issue_date": datetime.date(2026, 7, 12),
        "credential_id": "BUPCJV5QSI89",
        "verification_url": "https://coursera.org/verify/BUPCJV5QSI89",
        "is_featured": True,
        "display_order": 2,
        "description": "Online course authorized by Google and offered through Coursera.",
    },
    {
        "filename": "AI Fundamentals by Coursera.pdf",
        "title": "AI Fundamentals",
        "issuer": "Google",
        "platform": "Coursera",
        "category": CertificateCategory.AI_DATA,
        "credential_type": "Course Certificate",
        "issue_date": datetime.date(2026, 7, 11),
        "credential_id": "7LCDPD97K3D6",
        "verification_url": "https://coursera.org/verify/7LCDPD97K3D6",
        "is_featured": True,
        "display_order": 3,
        "description": "Online course authorized by Google and offered through Coursera.",
    },
    {
        "filename": "ISPR Internship Certificate.jpeg",
        "title": "ISPR Summer Internship — 2025",
        "issuer": "Inter Services Public Relations (ISPR)",
        "platform": "ISPR Directorate, Rawalpindi",
        "category": CertificateCategory.INTERNSHIP,
        "credential_type": "Internship Certificate",
        "issue_date": datetime.date(2025, 8, 22),
        "credential_id": "Ser No. 1122",
        "verification_url": "",
        "is_featured": True,
        "display_order": 4,
        "description": (
            "Successfully participated in the ISPR Summer Internship Programme 2025 "
            "(14 July 2025 to 22 August 2025) at ISPR Directorate, Hilal Road, Rawalpindi."
        ),
    },
    {
        "filename": "Excel Training by Udemy.pdf",
        "title": "Microsoft Excel Training — Beginner to Expert Level",
        "issuer": "Udemy",
        "platform": "Udemy (Instructor: ZK Tutorials)",
        "category": CertificateCategory.PRODUCTIVITY,
        "credential_type": "Certificate of Completion (10 hrs)",
        "issue_date": datetime.date(2025, 1, 27),
        "credential_id": "UC-af7b9d6c-8c84-499e-b7a2-1d3350d10fa4",
        "verification_url": "https://ude.my/UC-af7b9d6c-8c84-499e-b7a2-1d3350d10fa4",
        "is_featured": False,
        "display_order": 5,
        "description": "10-hour comprehensive Microsoft Excel training covering beginner to advanced workflows.",
    },
    {
        "filename": "CSS Language Course By Preshant Jain.jpeg",
        "title": "CSS Certification Test — YouTube Course",
        "issuer": "Complete Coding",
        "platform": "Prashant Jain",
        "category": CertificateCategory.PROGRAMMING,
        "credential_type": "Certificate of Completion",
        "issue_date": datetime.date(2024, 11, 9),
        "credential_id": "GPAUG36F",
        "verification_url": "",
        "is_featured": False,
        "display_order": 6,
        "description": "Successfully passed the CSS certification test conducted by Complete Coding.",
    },
    {
        "filename": "Microsoft Word Certificate By Udemy.pdf",
        "title": "Microsoft Word from Basic to Advanced",
        "issuer": "Udemy",
        "platform": "Udemy (Instructor: Click Learning)",
        "category": CertificateCategory.PRODUCTIVITY,
        "credential_type": "Certificate of Completion (4 hrs)",
        "issue_date": datetime.date(2024, 6, 5),
        "credential_id": "UC-44a54a70-32fb-42ec-a92d-2250cad73eb7",
        "verification_url": "https://ude.my/UC-44a54a70-32fb-42ec-a92d-2250cad73eb7",
        "is_featured": False,
        "display_order": 7,
        "description": "4-hour training covering professional documentation and advanced Word features.",
    },
    {
        "filename": "Digital Marketing & AI For Top 1% By WS Cube Tech.pdf",
        "title": "Strategic Digital Marketing & AI for Top 1% Marketers",
        "issuer": "WsCube Tech",
        "platform": "Masterclass",
        "category": CertificateCategory.MARKETING,
        "credential_type": "Certificate of Participation",
        "issue_date": datetime.date(2025, 2, 24),
        "credential_id": "WS/2025/1/32104",
        "verification_url": "",
        "is_featured": False,
        "display_order": 8,
        "description": "Participated in the WsCube Tech Masterclass on AI-powered strategic digital marketing.",
    },
    {
        "filename": "Paid Marketing 10X Conversion By WS Cube Tech.pdf",
        "title": "Paid Marketing 10X Conversion — Festive Strategies",
        "issuer": "WsCube Tech",
        "platform": "Masterclass",
        "category": CertificateCategory.MARKETING,
        "credential_type": "Certificate of Participation",
        "issue_date": datetime.date(2025, 2, 15),
        "credential_id": "WS/2025/1/30710",
        "verification_url": "",
        "is_featured": False,
        "display_order": 9,
        "description": "Masterclass on conversion-focused paid marketing strategies.",
    },
    {
        "filename": "Digital Marketing Fundamentals WS Cube Tech.pdf",
        "title": "Digital Marketing Fundamentals in 90 Minutes",
        "issuer": "WsCube Tech",
        "platform": "Masterclass",
        "category": CertificateCategory.MARKETING,
        "credential_type": "Certificate of Participation",
        "issue_date": datetime.date(2025, 2, 8),
        "credential_id": "WS/2025/1/29133",
        "verification_url": "",
        "is_featured": False,
        "display_order": 10,
        "description": "Masterclass covering foundational digital marketing concepts and channels.",
    },
]

# Skills balanced cleanly between Inner Orbit (ring 1) and Outer Orbit (ring 2)
INITIAL_SKILLS = [
    # Inner orbit (6 core geospatial & technical skills)
    ("GIS", SkillCategory.GIS_RS, SkillProficiencyStage.WORKING, "map", 1, "purple", 1),
    ("Remote Sensing", SkillCategory.GIS_RS, SkillProficiencyStage.WORKING, "satellite", 1, "green", 2),
    ("QGIS", SkillCategory.GIS_RS, SkillProficiencyStage.WORKING, "layers", 1, "purple", 3),
    ("Python", SkillCategory.PYTHON_DATA, SkillProficiencyStage.WORKING, "code-2", 1, "green", 4),
    ("Spatial Analysis", SkillCategory.GIS_RS, SkillProficiencyStage.WORKING, "crosshair", 1, "purple", 5),
    ("Google Earth Engine", SkillCategory.GIS_RS, SkillProficiencyStage.WORKING, "globe", 1, "green", 6),
    # Outer orbit (8 complementary skills)
    ("ArcGIS Pro", SkillCategory.GIS_RS, SkillProficiencyStage.WORKING, "compass", 2, "purple", 7),
    ("Cartography", SkillCategory.GIS_RS, SkillProficiencyStage.WORKING, "map-pin", 2, "green", 8),
    ("GeoPandas", SkillCategory.PYTHON_DATA, SkillProficiencyStage.LEARNING, "database", 2, "purple", 9),
    ("Rasterio", SkillCategory.PYTHON_DATA, SkillProficiencyStage.LEARNING, "grid", 2, "green", 10),
    ("Digital AI Tools", SkillCategory.AI_TOOLS, SkillProficiencyStage.PRACTICAL, "cpu", 2, "purple", 11),
    ("Web Technologies", SkillCategory.WEB_DIGITAL, SkillProficiencyStage.WORKING, "layout", 2, "green", 12),
    ("Research", SkillCategory.PROFESSIONAL, SkillProficiencyStage.PRACTICAL, "book-open", 2, "purple", 13),
    ("Teaching", SkillCategory.PROFESSIONAL, SkillProficiencyStage.PRACTICAL, "graduation-cap", 2, "green", 14),
]


def _render_pdf_thumbnail_bytes(pdf_path: Path, max_width: int = 900) -> bytes | None:
    """Render first page of a PDF to an optimized WebP thumbnail using pypdfium2."""
    try:
        import pypdfium2 as pdfium

        pdf = pdfium.PdfDocument(str(pdf_path))
        page = pdf[0]
        bitmap = page.render(scale=1.6)
        pil_image = bitmap.to_pil().convert("RGB")
        if pil_image.width > max_width:
            ratio = max_width / float(pil_image.width)
            pil_image = pil_image.resize(
                (max_width, int(pil_image.height * ratio)), Image.Resampling.LANCZOS
            )
        buf = io.BytesIO()
        pil_image.save(buf, format="WEBP", quality=84, method=4)
        pdf.close()
        return buf.getvalue()
    except Exception:
        return None


def _render_image_thumbnail_bytes(img_path: Path, max_width: int = 900) -> bytes | None:
    """Generate an optimized WebP thumbnail copy of an image certificate."""
    try:
        with Image.open(img_path) as im:
            rgb = im.convert("RGB")
            if rgb.width > max_width:
                ratio = max_width / float(rgb.width)
                rgb = rgb.resize((max_width, int(rgb.height * ratio)), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            rgb.save(buf, format="WEBP", quality=84, method=4)
            return buf.getvalue()
    except Exception:
        return None


class Command(BaseCommand):
    help = "Import initial verified profile data, skills, education, experience, internships, and certificates."

    def handle(self, *args, **options):
        source_dir = Path(settings.SOURCE_CONTENT_DIR)
        certs_dir = source_dir / "Certificates Received"
        static_images = Path(settings.BASE_DIR) / "static" / "images"

        # 1. Website Settings (singleton — never invent contact details)
        WebsiteSettings.get_solo()
        self.stdout.write(self.style.SUCCESS("✓ Website settings verified."))

        # 2. Profile & Hero portrait
        profile, created = Profile.objects.get_or_create(
            pk=1,
            defaults={
                "full_name": "Asad Rai",
                "legal_name_note": "Official certificate name: Asad Bashir",
                "brand_display": "ASAD RAI",
                "designation": "GIS & Remote Sensing Professional | Python & Digital AI Technologies",
                "specialization": "Geospatial Analysis • Satellite Imagery • Python & AI Workflows",
                "hero_introduction": (
                    "BS Remote Sensing and GIS graduate from University of Okara exploring "
                    "real-world spatial challenges through geospatial technologies, satellite "
                    "imagery, Python, and modern AI workflows."
                ),
                "short_biography": (
                    "I am a GIS and Remote Sensing graduate interested in using geospatial "
                    "technologies, spatial data, and programming to understand real-world "
                    "problems. My technical learning spans GIS software, satellite imagery, "
                    "Python, and web technologies — supported by hands-on teaching and "
                    "institutional internship experience."
                ),
                "primary_cta_label": "View My Experience",
                "secondary_cta_label": "Contact Me",
                "is_active": True,
            },
        )
        hero_src = static_images / "profile-hero.webp"
        avatar_src = static_images / "profile-avatar.webp"
        if hero_src.exists() and not profile.profile_image:
            profile.profile_image.save("profile-hero.webp", ContentFile(hero_src.read_bytes()), save=False)
        if avatar_src.exists() and not profile.avatar_image:
            profile.avatar_image.save("profile-avatar.webp", ContentFile(avatar_src.read_bytes()), save=False)
        profile.save()
        self.stdout.write(self.style.SUCCESS(f"✓ Profile {'created' if created else 'verified'}: {profile.full_name}"))

        # 3. Skills for circular orbit
        skill_created = 0
        for name, cat, stage, icon, ring, accent, order in INITIAL_SKILLS:
            _, was_created = Skill.objects.get_or_create(
                name=name,
                defaults={
                    "category": cat,
                    "stage": stage,
                    "icon_name": icon,
                    "show_in_orbit": True,
                    "orbit_ring": ring,
                    "accent_color": accent,
                    "display_order": order,
                    "is_published": True,
                    "verification_status": (
                        VerificationStatus.IN_PROGRESS
                        if stage == SkillProficiencyStage.LEARNING
                        else VerificationStatus.USER_CONFIRMED
                    ),
                },
            )
            if was_created:
                skill_created += 1
        self.stdout.write(self.style.SUCCESS(f"✓ Skills ready ({skill_created} new, {Skill.objects.count()} total)."))

        # 4. Education (strictly verified / reported from README)
        Education.objects.get_or_create(
            degree_title="BS Remote Sensing and GIS",
            defaults={
                "institution": "University of Okara",
                "department": "Department of Remote Sensing & GIS",
                "location": "Okara, Punjab, Pakistan",
                "start_year": 2022,
                "completion_year": 2026,
                "start_date_label": "14 Nov 2022",
                "completion_date_label": "27 Jul 2026",
                "grade_or_cgpa": "3.47 / 4.00 CGPA",
                "subject_areas": (
                    "Geographic Information Systems (GIS), Remote Sensing, Cartography, "
                    "Spatial Analysis, GIS Databases, Programming & MATLAB, "
                    "Object-Oriented Programming, Web GIS, Digital Image Processing, "
                    "Machine Learning, Planning & Disaster Management"
                ),
                "display_order": 1,
                "is_published": True,
                "verification_status": VerificationStatus.USER_CONFIRMED,
            },
        )
        Education.objects.get_or_create(
            degree_title="Intermediate",
            start_year=2019,
            completion_year=2021,
            defaults={
                "institution": "",
                "location": "Punjab, Pakistan",
                "display_order": 2,
                "is_published": True,
                "verification_status": VerificationStatus.NEEDS_VERIFICATION,
            },
        )
        Education.objects.get_or_create(
            degree_title="Matriculation",
            start_year=2017,
            completion_year=2019,
            defaults={
                "institution": "",
                "location": "Punjab, Pakistan",
                "display_order": 3,
                "is_published": True,
                "verification_status": VerificationStatus.NEEDS_VERIFICATION,
            },
        )
        self.stdout.write(self.style.SUCCESS(f"✓ Education entries ready ({Education.objects.count()} total)."))

        # 5. Experience (Teaching journey)
        Experience.objects.get_or_create(
            organization="The Paramount School of Science",
            job_title="Computer Head Teacher",
            defaults={
                "role_progression": "Teacher → Computer Head Teacher",
                "employment_type": EmploymentType.TEACHING,
                "location": "Okara, Punjab, Pakistan",
                "start_date": datetime.date(2021, 8, 15),
                "end_date": datetime.date(2026, 10, 20),
                "is_current": False,
                "summary": (
                    "Contributed to students' learning and school activities, with responsibilities "
                    "progressing from Teacher to Computer Head Teacher. Experience in education "
                    "strengthened instruction, communication, technology integration, and practical "
                    "learning activities."
                ),
                "responsibilities": (
                    "Delivered structured computer and academic instruction\n"
                    "Progressed into coordinating school computer learning activities\n"
                    "Supported effective classroom communication and digital literacy"
                ),
                "display_order": 1,
                "is_published": True,
                "verification_status": VerificationStatus.USER_CONFIRMED,
            },
        )
        self.stdout.write(self.style.SUCCESS(f"✓ Experience entries ready ({Experience.objects.count()} total)."))

        # 6. Certificates & centralized Documents (ALL 10 verified files)
        imported_docs = {}
        cert_created = 0
        if certs_dir.exists():
            for meta in VERIFIED_CERTIFICATES:
                file_path = certs_dir / meta["filename"]
                if not file_path.exists():
                    self.stdout.write(self.style.WARNING(f"  ! Missing file: {meta['filename']}"))
                    continue

                doc = Document.objects.filter(title=meta["title"]).first()
                if not doc:
                    category = (
                        DocumentCategory.INTERNSHIP
                        if meta["category"] == CertificateCategory.INTERNSHIP
                        else DocumentCategory.CERTIFICATE
                    )
                    doc = Document(
                        title=meta["title"],
                        description=meta["description"],
                        category=category,
                        visibility=DocumentVisibility.PUBLIC,
                    )
                    doc.file.save(meta["filename"], ContentFile(file_path.read_bytes()), save=False)
                    # Generate crisp WebP preview thumbnail
                    ext = file_path.suffix.lower()
                    thumb_bytes = (
                        _render_pdf_thumbnail_bytes(file_path)
                        if ext == ".pdf"
                        else _render_image_thumbnail_bytes(file_path)
                    )
                    if thumb_bytes:
                        doc.preview_image.save(
                            f"{file_path.stem}_preview.webp",
                            ContentFile(thumb_bytes),
                            save=False,
                        )
                    doc.original_filename = meta["filename"]
                    doc.save()

                imported_docs[meta["filename"]] = doc

                cert, was_created = Certificate.objects.get_or_create(
                    title=meta["title"],
                    defaults={
                        "issuing_organization": meta["issuer"],
                        "platform": meta["platform"],
                        "category": meta["category"],
                        "credential_type": meta["credential_type"],
                        "issue_date": meta["issue_date"],
                        "credential_id": meta["credential_id"],
                        "verification_url": meta["verification_url"],
                        "description": meta["description"],
                        "document": doc,
                        "is_featured": meta["is_featured"],
                        "display_order": meta["display_order"],
                        "is_published": True,
                        "verification_status": VerificationStatus.VERIFIED,
                    },
                )
                if was_created:
                    cert_created += 1
            self.stdout.write(
                self.style.SUCCESS(f"✓ Certificates imported ({cert_created} new, {Certificate.objects.count()} total).")
            )
        else:
            self.stdout.write(self.style.WARNING(f"! Certificates folder not found: {certs_dir}"))

        # 7. Internships
        ispr_doc = imported_docs.get("ISPR Internship Certificate.jpeg")
        Internship.objects.get_or_create(
            organization="Inter Services Public Relations (ISPR)",
            title="ISPR Summer Internship Programme 2025",
            defaults={
                "category": InternshipCategory.MEDIA_PR,
                "location": "ISPR Directorate, Hilal Road, Rawalpindi",
                "duration_label": "6 Weeks • Summer 2025",
                "start_date": datetime.date(2025, 7, 14),
                "end_date": datetime.date(2025, 8, 22),
                "is_ongoing": False,
                "description": (
                    "Selected student representative from University of Okara. Successfully "
                    "completed the ISPR Summer Internship Programme 2025 at the ISPR Directorate, "
                    "Rawalpindi. Certified by the Director General ISPR."
                ),
                "skills_gained": "Strategic Communication, Public Relations, Research, Institutional Exposure, Teamwork",
                "reference_number": "Ser No. 1122",
                "certificate_document": ispr_doc,
                "display_order": 1,
                "is_published": True,
                "verification_status": VerificationStatus.VERIFIED,
            },
        )
        # Keep Salva Group as an unpublished draft until responsibilities/dates are confirmed
        Internship.objects.get_or_create(
            organization="Salva Group of Industries",
            title="IT Research Associate",
            defaults={
                "category": InternshipCategory.IT_RESEARCH,
                "duration_label": "Started Oct 2026 (Draft)",
                "start_date": datetime.date(2026, 10, 23),
                "is_ongoing": True,
                "description": (
                    "Draft entry created from portfolio README. Confirm completed responsibilities "
                    "and dates inside the Admin Dashboard before publishing."
                ),
                "skills_gained": "AI Tools Research, Information Gathering, Technical Reporting",
                "display_order": 2,
                "is_published": False,
                "verification_status": VerificationStatus.NEEDS_VERIFICATION,
            },
        )
        self.stdout.write(self.style.SUCCESS(f"✓ Internships ready ({Internship.objects.count()} total)."))
        self.stdout.write(
            self.style.SUCCESS("All initial verified content imported cleanly without altering original files!")
        )
