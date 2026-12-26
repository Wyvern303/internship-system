from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import InternshipRequest, StudentProfile

User = get_user_model()


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = StudentProfile
        fields = ["id", "student_id", "full_name", "email", "gpa", "major"]
        extra_kwargs = {
            # Relax UniqueValidator so nested updates on an existing student_id pass validation
            "student_id": {"validators": []},
        }

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        return value


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = serializers.PrimaryKeyRelatedField(
        queryset=StudentProfile.objects.all(),
        required=False,
    )
    student_detail = StudentProfileSerializer(required=False)

    class Meta:
        model = InternshipRequest
        fields = [
            "id",
            "student",
            "student_detail",
            "company_name",
            "position",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def validate(self, data):
        start_date = data.get("start_date", getattr(self.instance, "start_date", None))
        end_date = data.get("end_date", getattr(self.instance, "end_date", None))

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError(
                {"end_date": "End date must be strictly after the start date."}
            )

        # Require either student ID or nested student_detail on create
        if self.instance is None and not data.get("student") and not data.get("student_detail"):
            request = self.context.get("request")
            if not (request and request.user.is_authenticated and hasattr(request.user, "student_profile")):
                raise serializers.ValidationError(
                    {"student": "Provide either 'student' ID or nested 'student_detail'."}
                )
        return data

    def _get_or_create_profile(self, student_data):
        student_id = student_data.get("student_id")
        if not student_id:
            raise serializers.ValidationError(
                {"student_detail": {"student_id": "This field is required."}}
            )

        profile = StudentProfile.objects.filter(student_id=student_id).first()
        if profile:
            for attr, value in student_data.items():
                setattr(profile, attr, value)
            profile.save()
            return profile

        request = self.context.get("request")
        if request and request.user.is_authenticated and not hasattr(request.user, "student_profile"):
            user = request.user
        else:
            user, _ = User.objects.get_or_create(
                username=f"student_{student_id}",
                defaults={"email": f"{student_id}@example.edu"},
            )

        return StudentProfile.objects.create(user=user, **student_data)

    def create(self, validated_data):
        student_data = validated_data.pop("student_detail", None)
        student = validated_data.pop("student", None)

        if student_data:
            student = self._get_or_create_profile(student_data)
        elif student is None:
            request = self.context.get("request")
            student = request.user.student_profile

        return InternshipRequest.objects.create(student=student, **validated_data)

    def update(self, instance, validated_data):
        student_data = validated_data.pop("student_detail", None)
        student = validated_data.pop("student", None)

        if student is not None:
            instance.student = student

        if student_data:
            profile = instance.student
            new_student_id = student_data.get("student_id")
            if (
                new_student_id
                and new_student_id != profile.student_id
                and StudentProfile.objects.filter(student_id=new_student_id)
                .exclude(pk=profile.pk)
                .exists()
            ):
                raise serializers.ValidationError(
                    {"student_detail": {"student_id": "This student_id is already taken."}}
                )
            for attr, value in student_data.items():
                setattr(profile, attr, value)
            profile.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["student_detail"] = StudentProfileSerializer(instance.student).data
        return data
