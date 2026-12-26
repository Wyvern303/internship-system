# DTI412 Lab 07 — Advanced Challenges (A, B, C)

Drop-in upgrade for `Wyvern303/internship-system` on top of commit `6664e2e`.

## Changes Included

- **Challenge A (`internships/serializers.py`)**: Overrode `create()` and `update()` in `InternshipRequestSerializer` so requests accept either a Foreign Key ID (`student`) or a nested `student_detail` object (`student_id`, `gpa`, `major`) to create or update a `StudentProfile`.
- **Challenge B (`internships/views.py`)**: Integrated `DjangoFilterBackend` and `rest_framework.filters.SearchFilter` on `InternshipRequestViewSet` (`?status=APPROVED` and `?search=TechCorp`).
- **Challenge C (`internships/permissions.py`)**: Added `IsStudentOrReadOnly` so authenticated users get read-only access while students can create/edit/delete only their own requests. `approve` / `reject` require `IsAdminUser`.

## Apply in 3 Quick Steps

1. Extract this zip into your `internship-system` repo root (replaces `serializers.py`, `views.py`, `tests.py`, and adds `permissions.py` + `LAB07_CHALLENGES.md`).
2. Install `django-filter` and add `'django_filters'` to `INSTALLED_APPS` in `config/settings.py`:
   ```bash
   pip install django-filter
   ```
   In `config/settings.py`:
   ```python
   INSTALLED_APPS = [
       ...
       'rest_framework',
       'django_filters',
       'internships',
   ]
   ```
   Also add `django-filter>=24.0,<25.0` to `requirements.txt`.
3. Run the automated test suite:
   ```bash
   python manage.py test internships
   ```
4. Commit and push:
   ```bash
   git add .
   git commit -m "Implement Lab 07 Advanced Challenges A, B, and C"
   git push origin main
   ```
