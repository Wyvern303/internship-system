from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import InternshipRequest


class InternshipTests(APITestCase):
    url = '/api/v1/internships/'

    def setUp(self):
        self.user = get_user_model().objects.create_user('student', 'student@example.org')
        self.client.force_authenticate(self.user)
        self.data = dict(company_name='Example', position='Intern',
                         start_date='2027-01-01', end_date='2027-04-01')

    def test_crud(self):
        self.assertEqual(self.client.get(self.url).data, [])
        response = self.client.post(self.url, dict(self.data, status='APPROVED', student=99), format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['status'], 'PENDING')
        self.assertEqual(response.data['student'], {
            'username': 'student', 'email': self.user.email, 'role': 'Student'})
        detail = f"{self.url}{response.data['id']}/"
        self.assertEqual(self.client.get(detail).status_code, 200)
        updated = self.client.put(detail, dict(self.data, position='Engineer'), format='json')
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data['position'], 'Engineer')
        self.assertEqual(self.client.patch(detail, {'position': 'Analyst'}, format='json').status_code, 200)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_filter(self):
        for status in ['APPROVED', 'PENDING']:
            InternshipRequest.objects.create(student=self.user, status=status, **self.data)
        items = self.client.get(self.url, {'status': 'APPROVED'}).data
        self.assertEqual([item['status'] for item in items], ['APPROVED'])

    def test_dates(self):
        for end in ['2027-01-01', '2026-12-31']:
            response = self.client.post(self.url, dict(self.data, end_date=end), format='json')
            self.assertEqual(response.status_code, 400)
        item = InternshipRequest.objects.create(student=self.user, **self.data)
        response = self.client.patch(f'{self.url}{item.pk}/', {'start_date': '2027-05-01'}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_permissions(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 403)
        item = InternshipRequest.objects.create(student=self.user, **self.data)
        self.client.force_authenticate(get_user_model().objects.create_user('other'))
        self.assertEqual(self.client.delete(f'{self.url}{item.pk}/').status_code, 404)
