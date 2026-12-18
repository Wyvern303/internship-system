from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import InternshipRequest


class StudentSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'role']

    def get_role(self, user):
        if user.is_superuser:
            return 'Admin'
        if any(group.name == 'Lecturer' for group in user.groups.all()):
            return 'Lecturer'
        return 'Student'


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)
    student_username = serializers.ReadOnlyField(source='student.username')

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_username', 'company_name', 'position',
                  'start_date', 'end_date', 'status', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and start >= end:
            raise serializers.ValidationError({'end_date': 'Must be after the start date.'})
        return attrs
