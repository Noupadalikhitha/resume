from mongoengine import (
    Document, StringField, ListField, IntField, FloatField,
    DateTimeField, BooleanField, DictField,
)
from datetime import datetime
import uuid


class Job(Document):
    EMPLOYMENT_TYPES = ('full-time', 'part-time', 'contract', 'internship', 'remote')

    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    title = StringField(required=True, max_length=200)
    company = StringField(required=True, max_length=200)
    department = StringField(max_length=200, default='')
    description = StringField(required=True)
    required_skills = ListField(StringField(), default=list)
    preferred_skills = ListField(StringField(), default=list)
    experience_min = IntField(default=0)
    experience_max = IntField(default=20)
    education = StringField(default='')
    salary_min = FloatField(default=0)
    salary_max = FloatField(default=0)
    location = StringField(default='')
    employment_type = StringField(choices=EMPLOYMENT_TYPES, default='full-time')
    created_by = StringField(required=True)
    is_archived = BooleanField(default=False)
    is_active = BooleanField(default=True)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'jobs',
        'indexes': ['title', 'company', 'department', 'is_active', '-created_at'],
    }

    def save(self, *args, **kwargs):
        self.updated_at = datetime.utcnow()
        return super().save(*args, **kwargs)
