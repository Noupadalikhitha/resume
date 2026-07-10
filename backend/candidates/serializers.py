import hashlib
import logging
import os
import uuid

from django.conf import settings
from rest_framework import serializers

from candidates.models import Candidate, MatchResult, Resume

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.doc'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


class CandidateSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    name = serializers.CharField()
    email = serializers.CharField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    linkedin = serializers.CharField(required=False, allow_blank=True)
    github = serializers.CharField(required=False, allow_blank=True)
    portfolio = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)
    skills = serializers.ListField(child=serializers.CharField(), read_only=True)
    skill_categories = serializers.DictField(read_only=True)
    education = serializers.ListField(read_only=True)
    experience = serializers.ListField(read_only=True)
    experience_years = serializers.FloatField(read_only=True)
    projects = serializers.ListField(read_only=True)
    certifications = serializers.ListField(read_only=True)
    languages = serializers.ListField(read_only=True)
    achievements = serializers.ListField(read_only=True)
    status = serializers.CharField(required=False)
    match_score = serializers.FloatField(read_only=True)
    ats_score = serializers.FloatField(read_only=True)
    job_id = serializers.CharField(required=False, allow_blank=True)
    resume_id = serializers.CharField(read_only=True)
    is_duplicate = serializers.BooleanField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)

    def to_representation(self, instance):
        return {
            'id': str(instance.id),
            'name': instance.name,
            'email': instance.email,
            'phone': instance.phone,
            'linkedin': instance.linkedin,
            'github': instance.github,
            'portfolio': instance.portfolio,
            'location': instance.location,
            'skills': instance.skills,
            'skill_categories': instance.skill_categories,
            'education': [
                {'description': e.description, 'degree': e.degree, 'institution': e.institution}
                for e in instance.education
            ],
            'experience': [
                {'description': e.description, 'years': e.years, 'company': e.company, 'title': e.title}
                for e in instance.experience
            ],
            'experience_years': instance.experience_years,
            'projects': [
                {'description': p.description, 'technologies': p.technologies}
                for p in instance.projects
            ],
            'certifications': instance.certifications,
            'languages': instance.languages,
            'achievements': instance.achievements,
            'internships': instance.internships,
            'publications': instance.publications,
            'status': instance.status,
            'match_score': instance.match_score,
            'ats_score': instance.ats_score,
            'job_id': instance.job_id,
            'resume_id': instance.resume_id,
            'is_duplicate': instance.is_duplicate,
            'duplicate_of': instance.duplicate_of,
            'created_at': instance.created_at.isoformat() if instance.created_at else None,
        }


class MatchResultSerializer(serializers.Serializer):
    def to_representation(self, instance):
        return {
            'id': str(instance.id),
            'candidate_id': instance.candidate_id,
            'job_id': instance.job_id,
            'overall_match': instance.overall_match,
            'semantic_similarity': instance.semantic_similarity,
            'skill_match': instance.skill_match,
            'experience_match': instance.experience_match,
            'education_match': instance.education_match,
            'project_relevance': instance.project_relevance,
            'certification_match': instance.certification_match,
            'recommendation': instance.recommendation,
            'missing_skills': instance.missing_skills,
            'strengths': instance.strengths,
            'weaknesses': instance.weaknesses,
            'interview_readiness': instance.interview_readiness,
            'hiring_recommendation': instance.hiring_recommendation,
            'summary': instance.summary,
        }


def validate_resume_file(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise serializers.ValidationError(f'Unsupported file type: {ext}. Allowed: PDF, DOCX')
    if file.size > MAX_FILE_SIZE:
        raise serializers.ValidationError('File size exceeds 10MB limit')
    return file
