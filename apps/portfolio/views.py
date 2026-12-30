"""Public single-page portfolio view, SEO endpoints, and read-only JSON API."""
import json

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.achievements.models import Achievement
from apps.certificates.models import Certificate, CertificateCategory
from apps.contact.forms import ContactForm
from apps.core.models import WebsiteSettings
from apps.education.models import Education
from apps.experience.models import Experience
from apps.internships.models import Internship, InternshipCategory
from apps.portfolio.models import Profile, Skill, SocialLink
from apps.portfolio.serializers import (
    AchievementSerializer,
    CertificateSerializer,
    EducationSerializer,
    ExperienceSerializer,
    InternshipSerializer,
    ProfileSerializer,
    SkillSerializer,
)


def _build_structured_data(request, profile, site_settings, social_links) -> str:
    """Build valid Schema.org Person JSON-LD strictly from verified DB content."""
    site_url = site_settings.canonical_url or request.build_absolute_uri("/").rstrip("/")
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": profile.full_name if profile else site_settings.site_name,
        "url": site_url,
        "jobTitle": profile.designation if profile else site_settings.brand_tagline,
        "description": site_settings.meta_description,
    }
    if site_settings.public_location:
        data["homeLocation"] = {
            "@type": "Place",
            "name": site_settings.public_location,
        }
    if site_settings.contact_email:
        data["email"] = f"mailto:{site_settings.contact_email}"
    same_as = [link.url for link in social_links if link.url.startswith(("http://", "https://"))]
    if same_as:
        data["sameAs"] = same_as
    return json.dumps(data, ensure_ascii=True)


@require_GET
def portfolio_index(request):
    """Render the complete single-page portfolio backed by live database records."""
    site_settings = WebsiteSettings.get_solo()
    profile = Profile.get_active()
    social_links = list(SocialLink.objects.filter(is_published=True).order_by("display_order", "name"))

    orbit_skills_inner = list(
        Skill.objects.filter(is_published=True, show_in_orbit=True, orbit_ring=1).order_by("display_order", "name")
    )
    orbit_skills_outer = list(
        Skill.objects.filter(is_published=True, show_in_orbit=True, orbit_ring=2).order_by("display_order", "name")
    )
    all_orbit_skills = orbit_skills_inner + orbit_skills_outer

    experiences = list(
        Experience.objects.filter(is_published=True)
        .select_related("supporting_document")
        .order_by("display_order", "-is_current", "-start_date")
    )
    internships = list(
        Internship.objects.filter(is_published=True)
        .select_related("certificate_document")
        .order_by("display_order", "-start_date")
    )
    internship_categories = sorted(
        {(item.category, item.get_category_display()) for item in internships},
        key=lambda x: x[1],
    )

    achievements = list(
        Achievement.objects.filter(is_published=True)
        .select_related("related_document")
        .order_by("display_order", "-date_awarded", "-created_at")
    )
    certificates = list(
        Certificate.objects.filter(is_published=True)
        .select_related("document")
        .order_by("display_order", "-is_featured", "-issue_date", "title")
    )
    certificate_categories = sorted(
        {(cert.category, cert.get_category_display()) for cert in certificates},
        key=lambda x: x[1],
    )

    educations = list(
        Education.objects.filter(is_published=True)
        .select_related("degree_document", "supporting_document")
        .order_by("display_order", "-completion_year", "-start_year")
    )

    # Factual highlights strictly derived from real verified database records
    primary_degree = educations[0] if educations else None
    verified_highlights = {
        "certificates_count": len(certificates),
        "internships_count": len(internships),
        "experience_count": len(experiences),
        "skills_count": Skill.objects.filter(is_published=True).count(),
        "primary_cgpa": primary_degree.grade_or_cgpa if primary_degree else "",
        "primary_institution": primary_degree.institution if primary_degree else "",
    }

    context = {
        "profile": profile,
        "orbit_skills_inner": orbit_skills_inner,
        "orbit_skills_outer": orbit_skills_outer,
        "all_orbit_skills": all_orbit_skills,
        "experiences": experiences,
        "internships": internships,
        "internship_categories": internship_categories,
        "achievements": achievements,
        "certificates": certificates,
        "certificate_categories": certificate_categories,
        "educations": educations,
        "verified_highlights": verified_highlights,
        "contact_form": ContactForm(),
        "structured_data_json": _build_structured_data(request, profile, site_settings, social_links),
        "site_url": site_settings.canonical_url or request.build_absolute_uri("/").rstrip("/"),
    }
    return render(request, "portfolio/index.html", context)


@require_GET
def robots_txt(request):
    """Serve SEO-friendly robots.txt disallowing admin/dashboard/private endpoints."""
    sitemap_url = request.build_absolute_uri("/sitemap.xml")
    return render(
        request,
        "robots.txt",
        {"sitemap_url": sitemap_url},
        content_type="text/plain; charset=utf-8",
    )


@require_GET
def health_check(request):
    """Lightweight health check endpoint for container/cloud hosting probes."""
    return JsonResponse({"status": "ok", "service": "asad-rai-portfolio"})


@api_view(["GET"])
@permission_classes([AllowAny])
def portfolio_api_overview(request):
    """Read-only public JSON API returning published portfolio content."""
    profile = Profile.get_active()
    return Response(
        {
            "profile": ProfileSerializer(profile).data if profile else None,
            "skills": SkillSerializer(
                Skill.objects.filter(is_published=True).order_by("display_order", "name"),
                many=True,
            ).data,
            "experience": ExperienceSerializer(
                Experience.objects.filter(is_published=True), many=True
            ).data,
            "internships": InternshipSerializer(
                Internship.objects.filter(is_published=True), many=True
            ).data,
            "achievements": AchievementSerializer(
                Achievement.objects.filter(is_published=True), many=True
            ).data,
            "certificates": CertificateSerializer(
                Certificate.objects.filter(is_published=True).select_related("document"),
                many=True,
            ).data,
            "education": EducationSerializer(
                Education.objects.filter(is_published=True), many=True
            ).data,
        }
    )


def custom_403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def custom_404(request, exception=None):
    return render(request, "errors/404.html", status=404)


def custom_500(request):
    return render(request, "errors/500.html", status=500)
