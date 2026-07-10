from mongoengine import (
    Document, StringField, ListField, FloatField, IntField,
    DateTimeField, DictField, BooleanField, EmbeddedDocument, EmbeddedDocumentField,
)
from datetime import datetime
import uuid


class ExperienceEntry(EmbeddedDocument):
    description = StringField()
    years = IntField(default=0)
    company = StringField(default='')
    title = StringField(default='')


class EducationEntry(EmbeddedDocument):
    description = StringField()
    degree = StringField(default='')
    institution = StringField(default='')


class ProjectEntry(EmbeddedDocument):
    description = StringField()
    technologies = ListField(StringField(), default=list)


class Resume(Document):
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id = StringField(required=True)
    file_name = StringField(required=True)
    file_path = StringField(required=True)
    file_type = StringField(default='pdf')
    file_size = IntField(default=0)
    raw_text = StringField(default='')
    uploaded_by = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'resumes', 'indexes': ['candidate_id', '-created_at']}


class Candidate(Document):
    STATUS_CHOICES = ('new', 'screening', 'interview', 'selected', 'rejected', 'archived')

    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    name = StringField(required=True)
    email = StringField(default='')
    phone = StringField(default='')
    linkedin = StringField(default='')
    github = StringField(default='')
    portfolio = StringField(default='')
    location = StringField(default='')
    skills = ListField(StringField(), default=list)
    skill_categories = DictField(default=dict)
    education = ListField(EmbeddedDocumentField(EducationEntry), default=list)
    experience = ListField(EmbeddedDocumentField(ExperienceEntry), default=list)
    experience_years = FloatField(default=0)
    projects = ListField(EmbeddedDocumentField(ProjectEntry), default=list)
    certifications = ListField(StringField(), default=list)
    languages = ListField(StringField(), default=list)
    achievements = ListField(StringField(), default=list)
    internships = ListField(StringField(), default=list)
    publications = ListField(StringField(), default=list)
    raw_text = StringField(default='')
    resume_id = StringField(default='')
    job_id = StringField(default='')
    status = StringField(choices=STATUS_CHOICES, default='new')
    match_score = FloatField(default=0)
    ats_score = FloatField(default=0)
    is_duplicate = BooleanField(default=False)
    duplicate_of = StringField(default='')
    uploaded_by = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'candidates',
        'indexes': ['name', 'email', 'skills', 'status', '-match_score', '-created_at'],
    }

    def save(self, *args, **kwargs):
        self.updated_at = datetime.utcnow()
        return super().save(*args, **kwargs)


class MatchResult(Document):
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id = StringField(required=True)
    job_id = StringField(required=True)
    overall_match = FloatField(default=0)
    semantic_similarity = FloatField(default=0)
    skill_match = FloatField(default=0)
    experience_match = FloatField(default=0)
    education_match = FloatField(default=0)
    project_relevance = FloatField(default=0)
    certification_match = FloatField(default=0)
    recommendation = StringField(default='')
    missing_skills = ListField(StringField(), default=list)
    strengths = ListField(StringField(), default=list)
    weaknesses = ListField(StringField(), default=list)
    interview_readiness = StringField(default='')
    hiring_recommendation = StringField(default='')
    summary = StringField(default='')
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'match_results',
        'indexes': ['candidate_id', 'job_id', '-overall_match'],
    }


class InterviewQuestion(Document):
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    candidate_id = StringField(required=True)
    job_id = StringField(default='')
    questions = ListField(DictField(), default=list)
    difficulty = StringField(default='medium')
    created_by = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'interview_questions', 'indexes': ['candidate_id', 'job_id']}
