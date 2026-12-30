"""DRF serializers for public read-only portfolio API endpoints."""
from rest_framework import serializers

from apps.achievements.models import Achievement
from apps.certificates.models import Certificate
from apps.education.models import Education
from apps.experience.models import Experience
from apps.internships.models import Internship
from apps.portfolio.models import Profile, Skill


class SkillSerializer(serializers.ModelSerializer):
    stage_label = serializers.CharField(source="get_stage_display", read_only=True)
    category_label = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Skill
        fields = ["id", "name", "category", "category_label", "stage", "stage_label", "icon_name", "show_in_orbit", "orbit_ring", "accent_color"]


class ExperienceSerializer(serializers.ModelSerializer):
    employment_type_label = serializers.CharField(source="get_employment_type_display", read_only=True)

    class Meta:
        model = Experience
        fields = ["id", "organization", "job_title", "role_progression", "employment_type_label", "start_date", "end_date", "is_current", "summary", "responsibilities_list", "achievements_list"]


class InternshipSerializer(serializers.ModelSerializer):
    category_label = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Internship
        fields = ["id", "organization", "title", "category", "category_label", "location", "duration_label", "start_date", "end_date", "description", "skills_list", "reference_number"]


class CertificateSerializer(serializers.ModelSerializer):
    category_label = serializers.CharField(source="get_category_display", read_only=True)
    document_slug = serializers.SerializerMethodField()

    class Meta:
        model = Certificate
        fields = ["id", "title", "issuing_organization", "platform", "category", "category_label", "credential_type", "issue_date", "credential_id", "verification_url", "is_featured", "document_slug"]

    def get_document_slug(self, obj):
        if obj.document and obj.document.is_public:
            return obj.document.slug
        return None


class AchievementSerializer(serializers.ModelSerializer):
    category_label = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Achievement
        fields = ["id", "title", "category", "category_label", "organization", "date_awarded", "description"]


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = ["id", "degree_title", "institution", "department", "period_display", "grade_or_cgpa", "subjects_list", "achievements_list"]


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["full_name", "brand_display", "designation", "specialization", "hero_introduction", "short_biography"]
