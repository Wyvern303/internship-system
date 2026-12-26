from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import InternshipRequest, StudentProfile

User = get_user_model()


class InternshipLab07APITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="somchai",
            email="somchai@example.edu",
            password="testpassword123",
            first_name="Somchai",
            last_name="Jaidee",
        )
        self.profile = StudentProfile.objects.create(
            user=self.user,
            student_id="65012345",
            gpa=Decimal("3.45"),
            major="Digital Technology",
        )

    def test_api_root_lists_router_endpoints(self):
        response = self.client.get("/api/v1/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("students", response.data)
        self.assertIn("requests", response.data)

    def test_create_internship_request_201(self):
        url = reverse("internship-request-list")
        payload = {
            "student": self.profile.id,
            "company_name": "TechCorp",
            "position": "Backend Intern",
            "start_date": "2027-01-15",
            "end_date": "2027-05-15",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "PENDING")
        self.assertEqual(response.data["student_detail"]["student_id"], "65012345")
        self.assertEqual(response.data["student_detail"]["full_name"], "Somchai Jaidee")

    def test_invalid_date_range_returns_400(self):
        url = reverse("internship-request-list")
        payload = {
            "student": self.profile.id,
            "company_name": "TechCorp",
            "position": "Backend Intern",
            "start_date": "2027-05-15",
            "end_date": "2027-01-15",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    def test_patch_validates_against_existing_start_date(self):
        req = InternshipRequest.objects.create(
            student=self.profile,
            company_name="TechCorp",
            position="Backend Intern",
            start_date=date(2027, 2, 1),
            end_date=date(2027, 5, 1),
        )
        url = reverse("internship-request-detail", args=[req.id])
        response = self.client.patch(url, {"end_date": "2027-01-15"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    def test_low_gpa_validation_returns_400(self):
        url = reverse("student-detail", args=[self.profile.id])
        response = self.client.patch(url, {"gpa": "1.75"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("gpa", response.data)

    def test_approve_action_returns_200(self):
        req = InternshipRequest.objects.create(
            student=self.profile,
            company_name="TechCorp",
            position="Backend Intern",
            start_date=date(2027, 2, 1),
            end_date=date(2027, 5, 1),
        )
        url = reverse("internship-request-approve-request", args=[req.id])
        response = self.client.post(url, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["message"], "Internship request successfully approved."
        )
        self.assertEqual(response.data["data"]["status"], "APPROVED")

    def test_reject_action_returns_200(self):
        req = InternshipRequest.objects.create(
            student=self.profile,
            company_name="TechCorp",
            position="Backend Intern",
            start_date=date(2027, 2, 1),
            end_date=date(2027, 5, 1),
        )
        url = reverse("internship-request-reject-request", args=[req.id])
        response = self.client.post(url, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["status"], "REJECTED")
