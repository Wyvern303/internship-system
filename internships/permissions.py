from rest_framework import permissions


class IsStudentOrReadOnly(permissions.BasePermission):
    """
    Challenge C:
    - Any authenticated user gets read-only access (GET, HEAD, OPTIONS).
    - Students can create requests and edit/delete only their own requests.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        return hasattr(request.user, "student_profile")

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        return obj.student.user == request.user
