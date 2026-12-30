"""Secure staff-only dashboard views for full portfolio content management."""
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from apps.achievements.models import Achievement
from apps.certificates.models import Certificate
from apps.contact.models import ContactMessage
from apps.core.models import WebsiteSettings
from apps.dashboard.forms import (
    AchievementForm,
    CertificateForm,
    DocumentForm,
    EducationForm,
    ExperienceForm,
    InternshipForm,
    ProfileForm,
    SkillForm,
    SocialLinkForm,
    WebsiteSettingsForm,
)
from apps.documents.models import Document
from apps.education.models import Education
from apps.experience.models import Experience
from apps.internships.models import Internship
from apps.portfolio.models import Profile, Skill, SocialLink


# Declarative module registry enabling consistent CRUD across all content types
MODULES = {
    "skills": {
        "model": Skill,
        "form": SkillForm,
        "title": "Skills & Orbit",
        "singular": "Skill",
        "icon": "orbit",
        "has_publish": True,
        "has_order": True,
        "search_fields": ["name", "category"],
        "columns": [
            ("Name", "name"),
            ("Category", "get_category_display"),
            ("Stage", "get_stage_display"),
            ("Orbit Ring", "orbit_ring"),
        ],
    },
    "experience": {
        "model": Experience,
        "form": ExperienceForm,
        "title": "Experience",
        "singular": "Experience Entry",
        "icon": "briefcase",
        "has_publish": True,
        "has_order": True,
        "search_fields": ["organization", "job_title"],
        "columns": [
            ("Role", "job_title"),
            ("Organization", "organization"),
            ("Period", "date_range_display"),
            ("Type", "get_employment_type_display"),
        ],
    },
    "internships": {
        "model": Internship,
        "form": InternshipForm,
        "title": "Internships",
        "singular": "Internship",
        "icon": "compass",
        "has_publish": True,
        "has_order": True,
        "search_fields": ["organization", "title", "reference_number"],
        "columns": [
            ("Title", "title"),
            ("Organization", "organization"),
            ("Category", "get_category_display"),
            ("Period", "date_range_display"),
        ],
    },
    "achievements": {
        "model": Achievement,
        "form": AchievementForm,
        "title": "Achievements",
        "singular": "Achievement",
        "icon": "award",
        "has_publish": True,
        "has_order": True,
        "search_fields": ["title", "organization"],
        "columns": [
            ("Title", "title"),
            ("Category", "get_category_display"),
            ("Organization", "organization"),
            ("Date", "date_awarded"),
        ],
    },
    "certificates": {
        "model": Certificate,
        "form": CertificateForm,
        "title": "Certificates",
        "singular": "Certificate",
        "icon": "badge-check",
        "has_publish": True,
        "has_order": True,
        "search_fields": ["title", "issuing_organization", "credential_id"],
        "columns": [
            ("Certificate", "title"),
            ("Issuer", "issuing_organization"),
            ("Issued", "issue_date"),
            ("Credential ID", "credential_id"),
        ],
    },
    "education": {
        "model": Education,
        "form": EducationForm,
        "title": "Education",
        "singular": "Education Entry",
        "icon": "graduation-cap",
        "has_publish": True,
        "has_order": True,
        "search_fields": ["degree_title", "institution"],
        "columns": [
            ("Degree", "degree_title"),
            ("Institution", "institution"),
            ("Period", "period_display"),
            ("Grade / CGPA", "grade_or_cgpa"),
        ],
    },
    "documents": {
        "model": Document,
        "form": DocumentForm,
        "title": "Documents",
        "singular": "Document",
        "icon": "file-text",
        "has_publish": False,
        "has_order": False,
        "search_fields": ["title", "description", "original_filename"],
        "columns": [
            ("Title", "title"),
            ("Category", "get_category_display"),
            ("Type", "file_type_label"),
            ("Visibility", "get_visibility_display"),
            ("Size", "file_size_display"),
        ],
    },
    "social-links": {
        "model": SocialLink,
        "form": SocialLinkForm,
        "title": "Social Links",
        "singular": "Social Link",
        "icon": "share-2",
        "has_publish": True,
        "has_order": True,
        "search_fields": ["name", "platform"],
        "columns": [
            ("Name", "name"),
            ("Platform", "get_platform_display"),
            ("URL", "url"),
        ],
    },
}


def staff_required(view_func):
    """Ensure only authenticated staff/superusers may access dashboard views."""

    @wraps(view_func)
    @login_required(login_url="dashboard:login")
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied("Administrator privileges are required.")
        return view_func(request, *args, **kwargs)

    return _wrapped


def _get_module_or_404(module_key: str) -> dict:
    config = MODULES.get(module_key)
    if not config:
        raise Http404("Unknown dashboard module.")
    return config


def _nav_context(active_section: str) -> dict:
    return {
        "dash_active": active_section,
        "dash_modules": [
            {"key": k, "title": v["title"], "icon": v["icon"]} for k, v in MODULES.items()
        ],
    }


@require_http_methods(["GET", "POST"])
def dashboard_login(request):
    """Secure admin login view protected by CSRF and django-axes rate limiting."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("dashboard:home")

    form = AuthenticationForm(request, data=request.POST or None)
    for field in form.fields.values():
        field.widget.attrs["class"] = "dash-input"

    if request.method == "POST":
        if form.is_valid():
            user = form.get_user()
            if not user.is_staff:
                messages.error(request, "This account does not have administrator access.")
            else:
                login(request, user)
                next_url = request.POST.get("next") or request.GET.get("next") or ""
                if next_url and url_has_allowed_host_and_scheme(
                    next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
                ):
                    return redirect(next_url)
                return redirect("dashboard:home")
        else:
            messages.error(request, "Invalid username or password.")

    return render(
        request,
        "dashboard/login.html",
        {"form": form, "next": request.GET.get("next", "")},
    )


@require_POST
def dashboard_logout(request):
    logout(request)
    messages.success(request, "You have been signed out securely.")
    return redirect("dashboard:login")


@staff_required
def dashboard_home(request):
    """Overview metrics and quick actions for the portfolio owner."""
    stats = [
        {"label": "Certificates", "count": Certificate.objects.count(), "published": Certificate.objects.filter(is_published=True).count(), "icon": "badge-check", "url": "certificates"},
        {"label": "Skills", "count": Skill.objects.count(), "published": Skill.objects.filter(is_published=True).count(), "icon": "orbit", "url": "skills"},
        {"label": "Experience", "count": Experience.objects.count(), "published": Experience.objects.filter(is_published=True).count(), "icon": "briefcase", "url": "experience"},
        {"label": "Internships", "count": Internship.objects.count(), "published": Internship.objects.filter(is_published=True).count(), "icon": "compass", "url": "internships"},
        {"label": "Achievements", "count": Achievement.objects.count(), "published": Achievement.objects.filter(is_published=True).count(), "icon": "award", "url": "achievements"},
        {"label": "Education", "count": Education.objects.count(), "published": Education.objects.filter(is_published=True).count(), "icon": "graduation-cap", "url": "education"},
        {"label": "Documents", "count": Document.objects.count(), "published": Document.objects.filter(visibility="public").count(), "icon": "file-text", "url": "documents"},
        {"label": "Unread Messages", "count": ContactMessage.objects.filter(is_read=False).count(), "published": ContactMessage.objects.count(), "icon": "mail", "url": None},
    ]
    recent_messages = ContactMessage.objects.all()[:5]
    recent_documents = Document.objects.all()[:5]

    context = {
        **_nav_context("home"),
        "stats": stats,
        "recent_messages": recent_messages,
        "recent_documents": recent_documents,
        "profile": Profile.get_active(),
    }
    return render(request, "dashboard/home.html", context)


@staff_required
@require_http_methods(["GET", "POST"])
def dashboard_profile(request):
    profile = Profile.get_active() or Profile.objects.create()
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile & hero details updated successfully.")
        return redirect("dashboard:profile")
    return render(
        request,
        "dashboard/form.html",
        {
            **_nav_context("profile"),
            "page_title": "Profile & Hero Section",
            "page_subtitle": "Manage your name, designation, hero intro, profile picture, CV link, and CTAs.",
            "form": form,
            "cancel_url": "dashboard:home",
            "is_singleton": True,
        },
    )


@staff_required
@require_http_methods(["GET", "POST"])
def dashboard_settings(request):
    site_settings = WebsiteSettings.get_solo()
    form = WebsiteSettingsForm(request.POST or None, instance=site_settings)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Website settings and SEO metadata updated.")
        return redirect("dashboard:settings")
    return render(
        request,
        "dashboard/form.html",
        {
            **_nav_context("settings"),
            "page_title": "Website Settings & SEO",
            "page_subtitle": "Configure contact email, WhatsApp number, availability badge, and SEO tags.",
            "form": form,
            "cancel_url": "dashboard:home",
            "is_singleton": True,
        },
    )


@staff_required
def module_list(request, module_key: str):
    config = _get_module_or_404(module_key)
    model = config["model"]
    qs = model.objects.all()

    query = (request.GET.get("q") or "").strip()
    if query and config["search_fields"]:
        q_obj = Q()
        for field in config["search_fields"]:
            q_obj |= Q(**{f"{field}__icontains": query})
        qs = qs.filter(q_obj)

    rows = []
    for obj in qs:
        cells = []
        for _label, attr in config["columns"]:
            val = getattr(obj, attr, "")
            if callable(val):
                val = val()
            cells.append(val if val not in (None, "") else "—")
        rows.append(
            {
                "obj": obj,
                "cells": cells,
                "is_published": getattr(obj, "is_published", None),
                "display_order": getattr(obj, "display_order", None),
                "verification_status": getattr(obj, "get_verification_status_display", None),
                "doc_slug": getattr(obj, "slug", None) if module_key == "documents" else None,
            }
        )

    return render(
        request,
        "dashboard/list.html",
        {
            **_nav_context(module_key),
            "module_key": module_key,
            "config": config,
            "rows": rows,
            "query": query,
            "column_headers": [label for label, _ in config["columns"]],
        },
    )


@staff_required
@require_http_methods(["GET", "POST"])
def module_create(request, module_key: str):
    config = _get_module_or_404(module_key)
    form = config["form"](request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        messages.success(request, f"{config['singular']} '{obj}' created successfully.")
        return redirect("dashboard:module_list", module_key=module_key)
    return render(
        request,
        "dashboard/form.html",
        {
            **_nav_context(module_key),
            "module_key": module_key,
            "page_title": f"Add {config['singular']}",
            "page_subtitle": f"Create a new record in {config['title']}.",
            "form": form,
            "cancel_url": "dashboard:module_list",
            "cancel_module": module_key,
        },
    )


@staff_required
@require_http_methods(["GET", "POST"])
def module_edit(request, module_key: str, pk: int):
    config = _get_module_or_404(module_key)
    obj = get_object_or_404(config["model"], pk=pk)
    form = config["form"](request.POST or None, request.FILES or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{config['singular']} updated successfully.")
        return redirect("dashboard:module_list", module_key=module_key)
    return render(
        request,
        "dashboard/form.html",
        {
            **_nav_context(module_key),
            "module_key": module_key,
            "obj": obj,
            "page_title": f"Edit {config['singular']}",
            "page_subtitle": f"Updating: {obj}",
            "form": form,
            "cancel_url": "dashboard:module_list",
            "cancel_module": module_key,
        },
    )


@staff_required
@require_http_methods(["GET", "POST"])
def module_delete(request, module_key: str, pk: int):
    config = _get_module_or_404(module_key)
    obj = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        label = str(obj)
        obj.delete()
        messages.success(request, f"Deleted '{label}'.")
        return redirect("dashboard:module_list", module_key=module_key)
    return render(
        request,
        "dashboard/confirm_delete.html",
        {
            **_nav_context(module_key),
            "module_key": module_key,
            "config": config,
            "obj": obj,
        },
    )


@staff_required
@require_POST
def module_toggle_publish(request, module_key: str, pk: int):
    config = _get_module_or_404(module_key)
    if not config["has_publish"]:
        raise Http404()
    obj = get_object_or_404(config["model"], pk=pk)
    obj.is_published = not obj.is_published
    obj.save(update_fields=["is_published", "updated_at"])
    status = "published" if obj.is_published else "unpublished"
    messages.success(request, f"'{obj}' is now {status}.")
    return redirect("dashboard:module_list", module_key=module_key)


@staff_required
@require_POST
def module_reorder(request, module_key: str, pk: int):
    config = _get_module_or_404(module_key)
    if not config["has_order"]:
        raise Http404()
    obj = get_object_or_404(config["model"], pk=pk)
    try:
        new_order = max(0, int(request.POST.get("display_order", obj.display_order)))
        obj.display_order = new_order
        obj.save(update_fields=["display_order", "updated_at"])
        messages.success(request, f"Updated order for '{obj}' to {new_order}.")
    except (ValueError, TypeError):
        messages.error(request, "Invalid order value.")
    return redirect("dashboard:module_list", module_key=module_key)


@staff_required
def messages_list(request):
    filter_state = request.GET.get("filter", "all")
    qs = ContactMessage.objects.all()
    if filter_state == "unread":
        qs = qs.filter(is_read=False, is_archived=False)
    elif filter_state == "archived":
        qs = qs.filter(is_archived=True)
    else:
        qs = qs.filter(is_archived=False)
    return render(
        request,
        "dashboard/messages.html",
        {
            **_nav_context("messages"),
            "contact_messages": qs,
            "filter_state": filter_state,
        },
    )


@staff_required
def message_detail(request, pk: int):
    msg = get_object_or_404(ContactMessage, pk=pk)
    if not msg.is_read:
        msg.is_read = True
        msg.save(update_fields=["is_read", "updated_at"])
    return render(
        request,
        "dashboard/message_detail.html",
        {**_nav_context("messages"), "contact_msg": msg},
    )


@staff_required
@require_POST
def message_action(request, pk: int):
    msg = get_object_or_404(ContactMessage, pk=pk)
    action = request.POST.get("action")
    if action == "toggle_read":
        msg.is_read = not msg.is_read
        msg.save(update_fields=["is_read", "updated_at"])
    elif action == "archive":
        msg.is_archived = not msg.is_archived
        msg.save(update_fields=["is_archived", "updated_at"])
    elif action == "delete":
        msg.delete()
        messages.success(request, "Message deleted.")
        return redirect("dashboard:messages_list")
    return redirect("dashboard:message_detail", pk=pk)
