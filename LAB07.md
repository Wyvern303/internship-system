# Lab 07 — DRF ModelViewSet & DefaultRouter Upgrade Guide

Drop-in patch for `Wyvern303/internship-system`. Keep `config/`, `accounts/`, `manage.py`, and `.gitignore` untouched.

## What Changed

- `internships/models.py`: Added `StudentProfile` and changed `InternshipRequest.student` to `ForeignKey(StudentProfile, related_name='internship_requests')`.
- `internships/serializers.py`: Replaced `StudentSerializer` with `StudentProfileSerializer` (`validate_gpa`) and added nested read-only `student_detail` + PATCH-safe date validation to `InternshipRequestSerializer`.
- `internships/views.py`: Refactored Lab 06 generic views into `StudentProfileViewSet` and `InternshipRequestViewSet` (`select_related('student__user')`, `@action` `approve` and `reject`).
- `internships/urls.py`: Replaced manual paths with `DefaultRouter` under `api/v1/` (`students` and `requests`).
- `internships/admin.py`: Registered `StudentProfile` and `InternshipRequest`.
- `internships/tests.py`: Added `APITestCase` checks for CRUD, validation (`400`), `/approve/` (`200`), and `/reject/` (`200`).
- `Lab07.postman_collection.json`: Ready-to-import Postman collection.

## Apply & Verify

1. Copy the contents of this archive into your `internship-system` repo root (overwriting the matching files inside `internships/`).
2. Reset local dev DB (only if you don't need old Lab 06 test rows) and re-migrate:
   ```bash
   rm db.sqlite3                                   # Windows: del db.sqlite3
   rm internships/migrations/000*.py               # keep __init__.py
   python manage.py makemigrations
   python manage.py migrate
   ```
3. Seed one `StudentProfile`:
   ```bash
   python manage.py shell -c "
   from django.contrib.auth import get_user_model
   from internships.models import StudentProfile
   User = get_user_model()
   u, _ = User.objects.get_or_create(
       username='somchai',
       defaults={'email': 'somchai@example.edu', 'first_name': 'Somchai', 'last_name': 'Jaidee'},
   )
   p, _ = StudentProfile.objects.get_or_create(
       user=u,
       defaults={'student_id': '65012345', 'gpa': '3.45', 'major': 'Digital Technology'},
   )
   print('Seeded StudentProfile ID:', p.id)
   "
   ```
4. Run tests and start the server:
   ```bash
   python manage.py test internships
   python manage.py runserver
   ```
5. Capture the 4 screenshots using `http://127.0.0.1:8000/api/v1/` and `Lab07.postman_collection.json`, then commit and push:
   ```bash
   git add .
   git commit -m "Refactor internships API to Lab 07 ModelViewSet, nested StudentProfile, and DefaultRouter"
   git push origin main
   ```
