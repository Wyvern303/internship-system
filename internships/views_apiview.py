from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


class InternshipRequestListAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        items = InternshipRequest.objects.select_related('student').prefetch_related('student__groups')
        return Response(InternshipRequestSerializer(items, many=True).data)

    def post(self, request):
        serializer = InternshipRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(student=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
