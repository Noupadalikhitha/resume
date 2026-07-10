from rest_framework import serializers
from jobs.models import Job


class JobSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    title = serializers.CharField(max_length=200)
    company = serializers.CharField(max_length=200)
    department = serializers.CharField(max_length=200, required=False, allow_blank=True)
    description = serializers.CharField()
    required_skills = serializers.ListField(child=serializers.CharField(), required=False)
    preferred_skills = serializers.ListField(child=serializers.CharField(), required=False)
    experience_min = serializers.IntegerField(required=False, default=0)
    experience_max = serializers.IntegerField(required=False, default=20)
    education = serializers.CharField(required=False, allow_blank=True)
    salary_min = serializers.FloatField(required=False, default=0)
    salary_max = serializers.FloatField(required=False, default=0)
    location = serializers.CharField(required=False, allow_blank=True)
    employment_type = serializers.ChoiceField(
        choices=['full-time', 'part-time', 'contract', 'internship', 'remote'],
        default='full-time',
    )
    is_archived = serializers.BooleanField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user.id
        job = Job(**validated_data)
        job.save()
        return job

    def update(self, instance, validated_data):
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        return instance

    def to_representation(self, instance):
        return {
            'id': str(instance.id),
            'title': instance.title,
            'company': instance.company,
            'department': instance.department,
            'description': instance.description,
            'required_skills': instance.required_skills,
            'preferred_skills': instance.preferred_skills,
            'experience_min': instance.experience_min,
            'experience_max': instance.experience_max,
            'education': instance.education,
            'salary_min': instance.salary_min,
            'salary_max': instance.salary_max,
            'location': instance.location,
            'employment_type': instance.employment_type,
            'is_archived': instance.is_archived,
            'is_active': instance.is_active,
            'created_at': instance.created_at.isoformat() if instance.created_at else None,
            'updated_at': instance.updated_at.isoformat() if instance.updated_at else None,
        }
