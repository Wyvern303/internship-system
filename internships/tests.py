from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import InternshipRequest, StudentProfile

User = get_user_model()


class InternshipLab07ChallengesTests(APITestCase):
    def setUp(self):
        self.student1_user = User.objects.create_user(
            username="somchai",
            email="somchai@example.edu",
            password="testpassword123",
            first_name="Somchai",
            last_name="Jaidee",
        )
        self.profile1 = StudentProfile.objects.create(
            user=self.student1_user,
            student_id="65012345",
            gpa=Decimal("3.45"),
            major="Digital Technology",
        )

        self.student2_user = User.objects.create_user(
            username="nina",
            email="nina@example.edu",
            password="testpassword123",
            first_name="Nina",
            last_name="Wong",
        )
        self.profile2 = StudentProfile.objects.create(
            user=self.student2_user,
            student_id="65067890",
            gpa=Decimal("3.70"),
            major="Software Engineering",
        )

        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.edu",
            password="adminpassword123",
        )

    # Challenge A: Writable Nested Serializer
    def test_create_with_nested_student_detail_creates_profile(self):
        self.client.force_authenticate(user=self.student1_user)
        url = reverse("internship-request-list")
        payload = {
            "student_detail": {
                "student_id": "66000001",
                "gpa": "3.80",
                "major": "Data Science",
            },
            "company_name": "TechCorp",
            "position": "Data Intern",
            "start_date": "2027-01-15",
            "end_date": "2027-05-15",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(StudentProfile.objects.filter(student_id="66000001").exists())
        self.assertEqual(response.data["student_detail"]["major"], "Data Science")

    def test_update_with_nested_student_detail_updates_profile(self):
        req = InternshipRequest.objects.create(
            student=self.profile1,
            company_name="TechCorp",
            position="Backend Intern",
            start_date=date(2027, 1, 15),
            end_date=date(2027, 5, 15),
        )
        self.client.force_authenticate(user=self.student1_user)
        url = reverse("internship-request-detail", args=[req.id])
        response = self.client.patch(
            url,
            {"student_detail": {"student_id": "65012345", "gpa": "3.90", "major": "AI"}},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile1.refresh_from_db()
        self.assertEqual(self.profile1.gpa, Decimal("3.90"))
        self.assertEqual(self.profile1.major, "AI")

    # Challenge B: Search & Filter
    def test_filter_by_status_and_search_by_company(self):
        InternshipRequest.objects.create(
            student=self.profile1,
            company_name="TechCorp",
            position="Backend Intern",
            start_date=date(2027, 1, 15),
            end_date=date(2027, 5, 15),
            status="APPROVED",
        )
        InternshipRequest.objects.create(
            student=self.profile1,
            company_name="OtherCo",
            position="QA Intern",
            start_date=date(2027, 2, 1),
            end_date=date(2027, 6, 1),
            status="PENDING",
        )
        self.client.force_authenticate(user=self.student1_user)
        url = reverse("internship-request-list")

        res_filter = self.client.get(f"{url}?status=APPROVED")
        self.assertEqual(res_filter.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_filter.data), 1)
        self.assertEqual(res_filter.data[0]["company_name"], "TechCorp")

        res_search = self.client.get(f"{url}?search=TechCorp")
        self.assertEqual(res_search.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_search.data), 1)
        self.assertEqual(res_search.data[0]["company_name"], "TechCorp")

    # Challenge C: IsStudentOrReadOnly
    def test_unauthenticated_request_denied(self):
        url = reverse("internship-request-list")
        response = self.client.get(url)
        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

    def test_other_student_has_read_only_access(self):
        req = InternshipRequest.objects.create(
            student=self.profile1,
            company_name="TechCorp",
            position="Backend Intern",
            start_date=date(2027, 1, 15),
            end_date=date(2027, 5, 15),
        )
        self.client.force_authenticate(user=self.student2_user)
        url = reverse("internship-request-detail", args=[req.id])

        # Can read
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)
        # Cannot edit or delete another student's request
        self.assertEqual(
            self.client.patch(url, {"position": "Hacked"}, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_approve_request(self):
        req = InternshipRequest.objects.create(
            student=self.profile1,
            company_name="TechCorp",
            position="Backend Intern",
            start_date=date(2027, 1, 15),
            end_date=date(2027, 5, 15),
        )
        self.client.force_authenticate(user=self.admin_user)
        url = reverse("internship-request-approve-request", args=[req.id])
        response = self.client.post(url, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["status"], "APPROVED")
