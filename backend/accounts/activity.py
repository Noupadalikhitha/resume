from mongoengine import Document, StringField, DateTimeField, DictField
from datetime import datetime
import uuid


class ActivityLog(Document):
    id = StringField(primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = StringField(required=True)
    action = StringField(required=True)
    resource_type = StringField(default='')
    resource_id = StringField(default='')
    details = DictField(default=dict)
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'activity_logs', 'indexes': ['user_id', '-created_at']}
