from django.contrib import admin

from .models import InternshipRequest, StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("student_id", "user", "gpa", "major")
    search_fields = (
        "student_id",
        "user__username",
        "user__first_name",
        "user__last_name",
        "major",
    )


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = (
        "company_name",
        "position",
        "student",
        "start_date",
        "end_date",
        "status",
    )
    list_filter = ("status",)
    search_fields = ("company_name", "position", "student__student_id")
