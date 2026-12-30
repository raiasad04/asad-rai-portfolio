"""Reusable ModelForm registry for the custom portfolio admin dashboard."""
from django import forms

from apps.achievements.models import Achievement
from apps.certificates.models import Certificate
from apps.core.models import WebsiteSettings
from apps.documents.models import Document
from apps.education.models import Education
from apps.experience.models import Experience
from apps.internships.models import Internship
from apps.portfolio.models import Profile, Skill, SocialLink


class StyledModelForm(forms.ModelForm):
    """Apply consistent obsidian glass input classes to all dashboard form fields."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "dash-checkbox")
            elif isinstance(widget, forms.ClearableFileInput):
                widget.attrs.setdefault("class", "dash-file-input")
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "dash-input dash-select")
            elif isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("class", "dash-input dash-textarea")
                widget.attrs.setdefault("rows", 4)
            else:
                widget.attrs.setdefault("class", "dash-input")


class ProfileForm(StyledModelForm):
    class Meta:
        model = Profile
        exclude = ("created_at", "updated_at")


class WebsiteSettingsForm(StyledModelForm):
    class Meta:
        model = WebsiteSettings
        exclude = ("created_at", "updated_at")


class SkillForm(StyledModelForm):
    class Meta:
        model = Skill
        exclude = ("created_at", "updated_at")


class ExperienceForm(StyledModelForm):
    class Meta:
        model = Experience
        exclude = ("created_at", "updated_at")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class InternshipForm(StyledModelForm):
    class Meta:
        model = Internship
        exclude = ("created_at", "updated_at")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class AchievementForm(StyledModelForm):
    class Meta:
        model = Achievement
        exclude = ("created_at", "updated_at")
        widgets = {
            "date_awarded": forms.DateInput(attrs={"type": "date"}),
        }


class CertificateForm(StyledModelForm):
    class Meta:
        model = Certificate
        exclude = ("created_at", "updated_at")
        widgets = {
            "issue_date": forms.DateInput(attrs={"type": "date"}),
            "expiry_date": forms.DateInput(attrs={"type": "date"}),
        }


class EducationForm(StyledModelForm):
    class Meta:
        model = Education
        exclude = ("created_at", "updated_at")


class DocumentForm(StyledModelForm):
    class Meta:
        model = Document
        fields = ["title", "description", "category", "visibility", "file", "preview_image"]


class SocialLinkForm(StyledModelForm):
    class Meta:
        model = SocialLink
        exclude = ("created_at", "updated_at")
