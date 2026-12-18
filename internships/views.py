from rest_framework import generics, permissions

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


class InternshipMixin:
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = InternshipRequestSerializer
    queryset = InternshipRequest.objects.select_related('student').prefetch_related(
        'student__groups'
    ).order_by('pk')


class InternshipRequestListCreateView(InternshipMixin, generics.ListCreateAPIView):
    def get_queryset(self):
        requests = super().get_queryset()
        status = self.request.query_params.get('status')
        return requests.filter(status=status) if status else requests

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class InternshipRequestDetailView(InternshipMixin, generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        requests = super().get_queryset()
        if self.request.method in permissions.SAFE_METHODS or self.request.user.is_staff:
            return requests
        return requests.filter(student=self.request.user)
