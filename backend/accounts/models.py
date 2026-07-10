from mongoengine import Document, StringField, EmailField, DateTimeField, BooleanField
from datetime import datetime
import uuid


class User(Document):
    ROLE_CHOICES = ('hr', 'recruiter', 'admin')

    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    email = EmailField(required=True, unique=True)
    password = StringField(required=True)
    first_name = StringField(max_length=100, default='')
    last_name = StringField(max_length=100, default='')
    role = StringField(choices=ROLE_CHOICES, default='recruiter')
    company = StringField(max_length=200, default='')
    department = StringField(max_length=200, default='')
    phone = StringField(max_length=20, default='')
    avatar = StringField(default='')
    is_active = BooleanField(default=True)
    is_staff = BooleanField(default=False)
    reset_token = StringField(default='')
    reset_token_expiry = DateTimeField()
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'users', 'indexes': ['email', 'role']}

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip() or self.email

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def save(self, *args, **kwargs):
        self.updated_at = datetime.utcnow()
        return super().save(*args, **kwargs)
